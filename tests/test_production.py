import io,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from wsgiref.validate import validator
import studio
from local_auth import Auth,make_config
from production import application_for,create_app

VALUES={'username':'deploy-fixture','password':'deploy-fixture-password','code':'deploy-fixture-code'}
class ProductionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.config=make_config(VALUES)
 def setUp(self):self.app=validator(application_for(Auth(self.config),'https://questions.example'))
 def call(self,path='/',method='GET',data=None,cookie='',csrf='',host='questions.example',origin='https://questions.example'):
  raw=json.dumps(data).encode() if data is not None else b'';result={}
  env={'REQUEST_METHOD':method,'SCRIPT_NAME':'','PATH_INFO':path,'QUERY_STRING':'','SERVER_NAME':'questions.example','SERVER_PORT':'443','SERVER_PROTOCOL':'HTTP/1.1','HTTP_HOST':host,'HTTP_ORIGIN':origin,'HTTP_COOKIE':cookie,'HTTP_X_STUDIO_CSRF':csrf,'CONTENT_TYPE':'application/json','CONTENT_LENGTH':str(len(raw)),'wsgi.version':(1,0),'wsgi.url_scheme':'https','wsgi.input':io.BytesIO(raw),'wsgi.errors':io.StringIO(),'wsgi.multithread':True,'wsgi.multiprocess':False,'wsgi.run_once':False}
  def start(status,headers,exc_info=None):result.update(status=int(status.split()[0]),headers=dict(headers))
  response=self.app(env,start)
  try:result['body']=b''.join(response)
  finally:response.close()
  return result
 def test_login_csrf_secure_cookie_and_logout(self):
  self.assertIn('登入問問',self.call()['body'].decode());self.assertEqual(self.call('/api/v1/cards')['status'],401)
  r=self.call('/api/v1/auth/login','POST',VALUES);self.assertEqual(r['status'],200)
  self.assertIn('Secure',r['headers']['Set-Cookie']);self.assertIn('HttpOnly',r['headers']['Set-Cookie']);cookie=r['headers']['Set-Cookie'].split(';')[0]
  self.assertIn('id="main"',self.call(cookie=cookie)['body'].decode())
  status=json.loads(self.call('/api/v1/auth/status',cookie=cookie)['body']);csrf=status['csrf']
  self.assertEqual(self.call('/api/v1/auth/logout','POST',{},cookie=cookie,csrf='wrong')['status'],403)
  self.assertEqual(self.call('/api/v1/auth/logout','POST',{},cookie=cookie,csrf=csrf)['status'],200)
  self.assertEqual(self.call('/app.js',cookie=cookie)['status'],401)
 def test_host_origin_health_and_methods(self):
  self.assertEqual(self.call(host='attacker.example')['status'],403)
  self.assertEqual(self.call('/api/v1/auth/login','POST',VALUES,origin='https://attacker.example')['status'],403)
  self.assertEqual(self.call('/healthz')['status'],200)
  self.assertEqual(self.call(method='OPTIONS')['status'],405)
  self.assertEqual(self.call(method='HEAD')['body'],b'')
 def test_only_explicit_https_aliases_are_allowed(self):
  self.app=validator(application_for(Auth(self.config),'https://questions.example',('https://questions-alias.example',)))
  self.assertEqual(self.call('/api/v1/auth/status',host='questions-alias.example')['status'],200)
  r=self.call('/api/v1/auth/login','POST',VALUES,host='questions-alias.example',origin='https://questions-alias.example')
  self.assertEqual(r['status'],200)
  self.assertEqual(self.call(host='unknown.example')['status'],403)
  with self.assertRaises(ValueError):application_for(Auth(self.config),'https://questions.example',('http://insecure.example',))
 def test_invalid_runtime_configuration_does_not_start(self):
  for settings in [{},{'STUDIO_DATA_DIR':'relative','STUDIO_AUTH_FILE':'/private/secret.json','PUBLIC_ORIGIN':'https://questions.example'}]:
   with self.assertRaises(ValueError):create_app(settings)
  for origin in ['http://questions.example','https://questions.example/path','https://name:password@questions.example']:
   with self.assertRaises(ValueError):application_for(Auth(self.config),origin)
 def test_restart_keeps_database_and_initialization_is_idempotent(self):
  previous=studio.DB_PATH
  try:
   with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);auth=root/'secret.json';auth.write_text(json.dumps(self.config));settings={'PUBLIC_ORIGIN':'https://questions.example','STUDIO_DATA_DIR':str(root/'persistent'),'STUDIO_AUTH_FILE':str(auth)}
    create_app(settings)
    with studio.connect() as c:
     c.execute('INSERT INTO activities(title) VALUES(?)',('Keep this activity',));count=c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0]
    create_app(settings)
    with studio.connect() as c:
     self.assertEqual(c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],count)
     self.assertEqual(c.execute('SELECT title FROM activities').fetchone()[0],'Keep this activity')
  finally:studio.DB_PATH=previous
