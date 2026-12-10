"""WSGI deployment entry. Requires a TLS reverse proxy and private runtime configuration."""
import io,json,os
from email.message import Message
from http import HTTPStatus
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlparse,quote
import studio
from local_auth import Auth

class WSGIRequest(studio.Handler):
 def __init__(self,environ,state):
  self.server=state;self.command=environ.get('REQUEST_METHOD','GET');self.headers=Message()
  for key,value in environ.items():
   if key.startswith('HTTP_'):self.headers[key[5:].replace('_','-')]=value
  for key in ('CONTENT_TYPE','CONTENT_LENGTH'):
   if environ.get(key):self.headers[key.replace('_','-')]=environ[key]
  self.path=quote(environ.get('PATH_INFO','/'),safe='/')
  if environ.get('QUERY_STRING'):self.path+='?'+environ['QUERY_STRING']
  self.rfile=environ.get('wsgi.input',io.BytesIO());self.wfile=io.BytesIO();self.response_headers=[];self.status=500
 def send_response(self,code,message=None):self.status=code
 def send_header(self,key,value):
  if key.lower()=='set-cookie':value+='; Secure'
  self.response_headers.append((key,str(value)))
 def end_headers(self):
  self.response_headers.append(('Strict-Transport-Security','max-age=31536000'))
 def execute(self):
  if self.path=='/healthz':self.send({'status':'ok'})
  elif self.command not in ('GET','POST','PATCH','DELETE','HEAD'):self.send({'message':'不支援此方法'},405,extra={'Allow':'GET, HEAD, POST, PATCH, DELETE'})
  else:self.handle_request('GET' if self.command=='HEAD' else self.command)
  return self.status,self.response_headers,self.wfile.getvalue()

def application_for(auth,origin,aliases=()):
 origins={value.rstrip('/') for value in (origin,*aliases)}
 hosts=set()
 for value in origins:
  parsed=urlparse(value)
  if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.path not in ('','/') or parsed.query or parsed.fragment:raise ValueError('PUBLIC_ORIGIN 必須是 HTTPS 網站網址，不含路徑或帳密。')
  hosts.add(parsed.netloc)
 state=SimpleNamespace(auth=auth,allowed_hosts=hosts,origins=origins)
 def application(environ,start_response):
  request=WSGIRequest(environ,state);status,headers,body=request.execute()
  start_response('%d %s'%(status,HTTPStatus(status).phrase),headers)
  return [b'' if request.command=='HEAD' else body]
 return application

def create_app(environ=None):
 settings=os.environ if environ is None else environ
 database_url=settings.get('DATABASE_URL')
 if settings.get('K_SERVICE') and not database_url:raise ValueError('Cloud Run 必須設定雲端 PostgreSQL 資料庫，不可使用暫存 SQLite。')
 origin=settings.get('PUBLIC_ORIGIN','');data_dir=Path(settings.get('STUDIO_DATA_DIR',''));auth_path=Path(settings.get('STUDIO_AUTH_FILE',''))
 if not database_url and (not settings.get('STUDIO_DATA_DIR') or not data_dir.is_absolute()):raise ValueError('STUDIO_DATA_DIR 必須指向持久化資料目錄。')
 if not settings.get('STUDIO_AUTH_FILE') or not auth_path.is_absolute():raise ValueError('STUDIO_AUTH_FILE 必須指向主機的私密設定檔。')
 # Load and validate secrets/origin before touching application data. No local fallbacks.
 aliases=tuple(x.strip() for x in settings.get('PUBLIC_ORIGIN_ALIASES','').split(',') if x.strip())
 auth=Auth.load(auth_path);application=application_for(auth,origin,aliases)
 studio.DATABASE_URL=database_url
 if not database_url:
  data_dir.mkdir(parents=True,exist_ok=True);studio.DB_PATH=data_dir/'studio.sqlite3'
 studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed();studio.complete_translations()
 from theme_migration import apply as themes
 from spoken_migration import apply as spoken
 from parent_self_content import apply as parents
 from bars_content import apply as bars
 with studio.connect() as c:
  c.execute('BEGIN IMMEDIATE')
  for migrate in (themes,spoken,parents,bars):migrate(c,studio.add_revision,studio.revision_record)
 from persistent_auth import DatabaseAuth
 return application_for(DatabaseAuth(auth.config,studio.connect),origin,aliases)

if __name__=='__main__':
 try:
  app=create_app()
  from waitress import serve
 except Exception:raise SystemExit('無法啟動正式服務；請確認套件、HTTPS 網址、持久化目錄與私密設定。')
 # Shared sessions and rate limits use the database. Put this process behind host-managed TLS.
 serve(app,host='0.0.0.0',port=int(os.environ.get('PORT','8080')),threads=4,url_scheme='https',max_request_body_size=200000,expose_tracebacks=False)
