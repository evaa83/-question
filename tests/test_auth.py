import http.cookiejar,json,tempfile,threading,unittest
from pathlib import Path
from urllib.request import Request,build_opener,HTTPCookieProcessor
from urllib.error import HTTPError
import studio
from local_auth import Auth,make_config,TTL

# Deliberately fictitious credentials; never import a user's local configuration in tests.
VALUES={'username':'fixture-user','password':'fixture-password','code':'fixture-code'}
class AuthTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.config=make_config(VALUES)
 def setUp(self):
  self.server=studio.ThreadingHTTPServer(('127.0.0.1',0),studio.Handler);self.base='http://127.0.0.1:'+str(self.server.server_address[1]);self.server.allowed_hosts={self.base.split('//')[1]};self.server.origins={self.base};self.server.auth=Auth(self.config)
  self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.client=build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join()
 def call(self,path,body=None,client=None,csrf=None,origin=True):
  headers={'Content-Type':'application/json'}
  if origin:headers['Origin']=self.base
  if csrf:headers['X-Studio-CSRF']=csrf
  req=Request(self.base+path,data=None if body is None else json.dumps(body).encode(),headers=headers)
  try:r=(client or self.client).open(req)
  except HTTPError as e:r=e
  raw=r.read().decode();return r.status,json.loads(raw) if r.headers.get_content_type()=='application/json' else raw,r.headers
 def login(self):return self.call('/api/v1/auth/login',VALUES)
 def test_anonymous_cannot_read_cards_photos_or_application(self):
  status,html,headers=self.call('/');self.assertEqual(status,200);self.assertIn('登入問問',html);self.assertNotIn('id="main"',html);self.assertIsNone(headers.get('Set-Cookie'))
  for path in ['/api/v1/bootstrap','/api/v1/cards','/api/v1/activities','/api/v1/manage','/app.js','/photos/IMG_6346.jpeg','/.local/auth.json','/username.docx']:
   self.assertEqual(self.call(path)[0],401,path)
  self.assertEqual(self.call('/api/v1/auth/status')[1],{'authenticated':False})
 def test_all_three_fields_and_origin_required(self):
  self.assertEqual(self.call('/api/v1/auth/login',VALUES,origin=False)[0],403)
  for key in VALUES:
   wrong=dict(VALUES);wrong[key]='wrong';self.assertEqual(self.call('/api/v1/auth/login',wrong)[0],401)
  self.assertFalse(self.call('/api/v1/auth/status')[1]['authenticated'])
  status,data,headers=self.login();self.assertEqual(status,200);self.assertIn('HttpOnly',headers['Set-Cookie']);self.assertIn('SameSite=Strict',headers['Set-Cookie']);self.assertNotIn(VALUES['password'],headers['Set-Cookie'])
  self.assertIn('id="main"',self.call('/')[1])
 def test_session_rotation_csrf_and_logout(self):
  self.login();first=self.call('/api/v1/auth/status')[1]['csrf'];self.assertEqual(self.call('/api/v1/auth/logout',{},csrf='bad')[0],403)
  self.login();second=self.call('/api/v1/auth/status')[1]['csrf'];self.assertNotEqual(first,second);self.assertEqual(len(self.server.auth.sessions),1)
  self.assertEqual(self.call('/api/v1/auth/logout',{},csrf=second)[0],200);self.assertFalse(self.call('/api/v1/auth/status')[1]['authenticated']);self.assertEqual(self.call('/app.js')[0],401)
 def test_rate_limit_and_expiration(self):
  now=[100.0];auth=Auth(self.config,clock=lambda:now[0]);self.server.auth=auth
  for i in range(5):self.assertEqual(self.call('/api/v1/auth/login',{})[0],401)
  self.assertEqual(self.login()[0],429);now[0]+=61;self.assertEqual(self.login()[0],200)
  now[0]+=TTL;self.assertFalse(self.call('/api/v1/auth/status')[1]['authenticated'])
 def test_hash_config_contains_no_plaintext(self):
  serialized=json.dumps(self.config)
  for value in VALUES.values():self.assertNotIn(value,serialized)
  self.assertEqual(len({f['salt'] for f in self.config['fields'].values()}),3)
