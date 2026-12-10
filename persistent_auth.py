"""Shared sessions and login attempt limits, stored in the application database."""
import hashlib,json,secrets,time
from local_auth import Auth,TTL

class DatabaseAuth(Auth):
 def __init__(self,config,connect,clock=time.time):
  super().__init__(config,clock=clock);self.connect=connect
  self.credential_version=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()
  with connect() as c:
   c.execute('BEGIN IMMEDIATE')
   c.execute('CREATE TABLE IF NOT EXISTS auth_sessions(token_hash TEXT PRIMARY KEY, csrf TEXT NOT NULL, expires_at DOUBLE PRECISION NOT NULL, credential_version TEXT NOT NULL)')
   c.execute('CREATE TABLE IF NOT EXISTS auth_attempts(attempt_id TEXT PRIMARY KEY, attempted_at DOUBLE PRECISION NOT NULL)')
 @staticmethod
 def key(token):return hashlib.sha256(token.encode()).hexdigest()
 def login(self,values):
  attempt=secrets.token_hex(16);now=self.clock()
  with self.connect() as c:
   c.execute('BEGIN IMMEDIATE');c.execute('DELETE FROM auth_attempts WHERE attempted_at<=?',(now-60,))
   if c.execute('SELECT COUNT(*) FROM auth_attempts').fetchone()[0]>=5:return None,429
   c.execute('INSERT INTO auth_attempts VALUES(?,?)',(attempt,now))
  # Each attempt checks all credential fields using the existing password hashing implementation.
  # The shared DB reservation above is the authoritative rate limit, even across processes.
  verifier=Auth(self.config);token,status=verifier.login(values)
  if status!=200:return None,status
  csrf=verifier.session(token)['csrf']
  with self.connect() as c:
   c.execute('DELETE FROM auth_attempts WHERE attempt_id=?',(attempt,))
   c.execute('DELETE FROM auth_sessions WHERE expires_at<=?',(now,))
   c.execute('INSERT INTO auth_sessions VALUES(?,?,?,?)',(self.key(token),csrf,now+TTL,self.credential_version))
  return token,200
 def session(self,token):
  if not token or len(token)>256:return None
  with self.connect() as c:
   row=c.execute('SELECT csrf,expires_at FROM auth_sessions WHERE token_hash=? AND credential_version=?',(self.key(token),self.credential_version)).fetchone()
   if row and row['expires_at']>self.clock():return {'csrf':row['csrf']}
   if row:c.execute('DELETE FROM auth_sessions WHERE token_hash=?',(self.key(token),))
  return None
 def logout(self,token):
  if token:
   with self.connect() as c:c.execute('DELETE FROM auth_sessions WHERE token_hash=?',(self.key(token),))
