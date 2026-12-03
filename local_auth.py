"""Local-only authentication. Credential values must never be logged or committed."""
import hashlib,hmac,json,os,re,secrets,threading,time
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

AUTH_PATH=Path(__file__).resolve().parent/'.local'/'auth.json'
ITERATIONS=600000
TTL=8*60*60

def read_credentials(path):
 with ZipFile(path) as z:root=ET.fromstring(z.read('word/document.xml'))
 ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'};values={}
 for p in root.findall('.//w:p',ns):
  text=''.join(p.itertext()).strip()
  m=re.match(r'^(username|password|code)\s*[:：=]\s*(.+)$',text,re.I)
  if m:values[m[1].lower()]=m[2].strip()
 if set(values)!={'username','password','code'} or not all(values.values()):raise ValueError('檔案需有 username、password、code 三行，各以冒號分隔。')
 return values

def make_config(values):
 fields={}
 for key in ('username','password','code'):
  salt=secrets.token_hex(16)
  fields[key]={'salt':salt,'hash':hashlib.pbkdf2_hmac('sha256',values[key].encode(),bytes.fromhex(salt),ITERATIONS).hex()}
 return {'version':1,'algorithm':'pbkdf2-sha256','iterations':ITERATIONS,'fields':fields}

def configure(source,destination=AUTH_PATH):
 values=read_credentials(source);config=make_config(values)
 destination.parent.mkdir(mode=0o700,parents=True,exist_ok=True);os.chmod(destination.parent,0o700)
 temp=destination.with_name('.auth-'+secrets.token_hex(8)+'.tmp')
 try:
  fd=os.open(str(temp),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'w') as f:json.dump(config,f)
  os.replace(temp,destination);os.chmod(destination,0o600)
 finally:
  if temp.exists():temp.unlink()

class Auth:
 def __init__(self,config,clock=time.monotonic):
  if config.get('version')!=1 or config.get('algorithm')!='pbkdf2-sha256' or config.get('iterations')!=ITERATIONS:raise ValueError('登入設定格式不正確')
  self.config=config;self.clock=clock;self.lock=threading.Lock();self.sessions={};self.failures=[]
  for key in ('username','password','code'):
   v=config['fields'][key]
   if len(bytes.fromhex(v['salt']))!=16 or len(bytes.fromhex(v['hash']))!=32:raise ValueError('登入設定格式不正確')
 @classmethod
 def load(cls,path=AUTH_PATH):return cls(json.loads(path.read_text()))
 def login(self,values):
  with self.lock:
   now=self.clock();self.failures=[t for t in self.failures if now-t<60]
   if len(self.failures)>=5:return None,429
   self.failures.append(now) # Reserve an attempt before hashing to limit concurrent guesses.
   valid=True
   for key in ('username','password','code'):
    value=values.get(key,'')
    if not isinstance(value,str) or len(value)>1024:value='';valid=False
    field=self.config['fields'][key]
    actual=hashlib.pbkdf2_hmac('sha256',value.encode(),bytes.fromhex(field['salt']),ITERATIONS).hex()
    valid=hmac.compare_digest(actual,field['hash']) and valid
   if not valid:return None,401
   self.failures.clear()
   self.sessions={k:v for k,v in self.sessions.items() if now-v['created']<TTL}
   token=secrets.token_urlsafe(32);self.sessions[token]={'created':now,'csrf':secrets.token_urlsafe(32)}
   return token,200
 def session(self,token):
  with self.lock:
   s=self.sessions.get(token)
   if s and self.clock()-s['created']<TTL:return dict(s)
   self.sessions.pop(token,None);return None
 def logout(self,token):
  with self.lock:self.sessions.pop(token,None)

if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description='Import local login configuration without displaying secrets.')
 parser.add_argument('--from-docx',type=Path,default=Path.home()/'Desktop'/'username.docx');args=parser.parse_args()
 try:configure(args.from_docx)
 except Exception:raise SystemExit('無法建立登入設定；請確認檔案格式與讀取權限。')
 print('本機登入設定已儲存；未顯示或儲存明文資料。')
