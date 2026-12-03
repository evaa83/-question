import copy, http.cookiejar, json, secrets, sys, tempfile, threading, unittest
from pathlib import Path
from urllib.request import Request, build_opener, HTTPCookieProcessor
from urllib.error import HTTPError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio
from local_auth import Auth, make_config

class StudioTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory(); studio.DB_PATH=Path(cls.tmp.name)/'test.sqlite3';studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed()
  cls.server=studio.ThreadingHTTPServer(('127.0.0.1',0),studio.Handler);port=cls.server.server_address[1]
  cls.server.auth=Auth(make_config({'username':'test-user','password':'test-password','code':'test-code'}));cls.base='http://127.0.0.1:'+str(port)
  cls.server.allowed_hosts={'127.0.0.1:'+str(port)};cls.server.origins={cls.base}
  cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
  cls.client=build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
  req=Request(cls.base+'/api/v1/auth/login',data=json.dumps({'username':'test-user','password':'test-password','code':'test-code'}).encode(),headers={'Origin':cls.base,'Content-Type':'application/json'})
  cls.client.open(req).read();cls.server.csrf=json.load(cls.client.open(cls.base+'/api/v1/auth/status'))['csrf']
 @classmethod
 def tearDownClass(cls): cls.server.shutdown();cls.server.server_close();cls.tmp.cleanup()
 def call(self,path,method='GET',data=None,client=None,csrf=True):
  headers={'Content-Type':'application/json','Origin':self.base}
  if csrf: headers['X-Studio-CSRF']=self.server.csrf
  req=Request(self.base+'/api/v1'+path,data=None if data is None else json.dumps(data).encode(),method=method,headers=headers)
  try:
   r=(client or self.client).open(req);body=r.read().decode();return r.status,json.loads(body) if r.headers.get('Content-Type','').startswith('application/json') else body
  except HTTPError as e:return e.code,json.loads(e.read())
 def test_01_import_idempotence_and_duplicate(self):
  p=studio.preview_import();self.assertEqual([x['count'] for x in p['batches']],[30,24,30,22,25,22,30,17]);self.assertEqual(p['total'],200);self.assertEqual(p['cover_count'],0)
  self.assertEqual(studio.commit_import(p)['inserted'],0);self.assertEqual(len(p['duplicates']),1)
  self.assertEqual(p['duplicates'][0]['occurrences'],[{'batch':2,'item':13},{'batch':3,'item':2}])
 def test_02_same_version_age_context_sharing(self):
  f=dict(ages=['6–9'],contexts=['課堂'],max_disclosure='低',sharing='公開分享');cards=studio.search(f)
  self.assertGreater(len(cards),5);self.assertTrue(all('6–9' in v['ages'] and '課堂' in v['contexts'] and v['rules']['課堂']['sharing']=='公開分享' for v in cards))
  child=next(v for v in cards if v['card_id']=='QTS-107');self.assertEqual(child['kind'],'同義改寫')
  self.assertNotIn('QTS-010',[v['card_id'] for v in cards]);self.assertEqual(studio.search(dict(ages=['6–9'],contexts=['團隊工作坊'],topics=['衝突'])),[])
  f['ages']=['6–9','18+'];f['age_match']='all';self.assertNotIn('QTS-107',[v['card_id'] for v in studio.search(f)])
  with studio.connect() as c:v=studio.revision_record(c,'QTS-107-V02')
  v['contexts']=['課堂','親子對話'];v['rules']['課堂']['sharing']='私下使用'
  self.assertFalse(studio.matches(v,dict(contexts=['課堂'],sharing='公開分享')))
 def test_03_search_and_relationships(self):
  self.assertTrue(studio.search({'q':'紓解壓力'}));self.assertTrue(studio.search({'q':'healthy habits'}));self.assertEqual(len(studio.search({'q':'QTS-107'})),1);self.assertEqual(studio.search({'q':'不存在 xyz999'}),[])
  with studio.connect() as c:
   child=studio.revision_record(c,'QTS-107-V02');extended=studio.revision_record(c,'EXT-001-V01')
  self.assertEqual(child['en'],'How do you in general handle conflicts?');self.assertEqual(extended['source_card'],'QTS-020');self.assertIn('try a job',extended['en'])
 def test_04_authorization_and_csrf(self):
  self.assertEqual(self.call('/cards',client=build_opener())[0],401)
  self.assertEqual(self.call('/activities','POST',{'title':'blocked'},csrf=False)[0],403)
  self.assertEqual(self.call('/bootstrap')[0],200)
 def test_05_revision_conflict_snapshot_and_restore(self):
  with studio.connect() as c:v=studio.revision_record(c,'QTS-003-V01')
  _,a=self.call('/activities','POST',{'title':'修訂測試'});self.assertEqual(self.call('/activities/'+str(a['id']),'PATCH',{'add_revision':v['revision_id']})[0],200)
  content={k:copy.deepcopy(v[k]) for k in ['zh','en','ages','contexts','purpose','topics','disclosure','pilot','note','rules']};content['zh']='新的翻譯測試'
  status,new=self.call('/versions/'+v['id'],'PATCH',dict(expected_revision=v['latest_revision'],content=content));self.assertEqual(status,200)
  self.assertEqual(self.call('/versions/'+v['id'],'PATCH',dict(expected_revision=v['latest_revision'],content=content))[0],409)
  self.assertEqual(studio.search({'q':'QTS-003'})[0]['zh'],v['zh'])
  self.assertEqual(self.call('/versions/'+v['id']+'/publish','POST',dict(expected_revision=new['latest_revision']))[0],200)
  self.assertEqual(studio.search({'q':'QTS-003'})[0]['zh'],'新的翻譯測試')
  _,export=self.call('/activities/%d/export'%a['id']);self.assertIn(v['zh'],export);self.assertNotIn('新的翻譯測試',export)
  self.call('/versions/'+v['id']+'/archive','POST',dict(expected_revision=new['latest_revision']))
  self.assertEqual(studio.search({'q':'QTS-003'}),[]);self.assertIn('已封存',self.call('/activities/%d/export'%a['id'])[1])
  status,restored=self.call('/versions/'+v['id']+'/restore','POST',dict(expected_revision=new['latest_revision'],revision_id=v['revision_id']));self.assertEqual(status,200);self.assertGreater(restored['revision_no'],new['revision_no'])
 def test_06_activities_order_notes_persistence(self):
  vs=studio.search({'q':'學'});_,a=self.call('/activities','POST',{'title':'排序測試'})
  for v in vs[:2]:_,a=self.call('/activities/'+str(a['id']),'PATCH',{'add_revision':v['revision_id']})
  items=[{'id':x['id'],'note':'備註 '+str(i)} for i,x in enumerate(reversed(a['items']))]
  _,a=self.call('/activities/'+str(a['id']),'PATCH',{'items':items});self.assertEqual([x['id'] for x in a['items']],[x['id'] for x in items]);self.assertIn('備註 0',self.call('/activities/%d/export'%a['id'])[1])
  self.assertEqual(self.call('/activities/'+str(a['id']),'PATCH',{'items':[{'id':999999}]})[0],422)
 def test_07_duplicate_merge_and_sources(self):
  _,d=self.call('/duplicates');self.assertFalse(d['candidates'][0]['merged']);sources=d['candidates'][0]['sources']
  self.assertEqual(self.call('/duplicates/merge','POST',{'keep':sources[0]['card_id'],'other':sources[1]['card_id']})[0],200)
  _,d=self.call('/duplicates');self.assertTrue(d['candidates'][0]['merged']);self.assertEqual(studio.commit_import(studio.preview_import())['inserted'],0)
  with studio.connect() as c:v=studio.revision_record(c,sources[0]['card_id']+'-V01')
  self.assertEqual(len(v['sources']),2)
 def test_08_create_variants_and_extensions(self):
  status,v=self.call('/cards/QTS-020/versions','POST',{'kind':'同義改寫'})
  self.assertEqual(status,201);self.assertEqual(v['card_id'],'QTS-020');self.assertEqual(v['state'],'草稿');self.assertTrue(v['en']);self.assertEqual(v['zh'],'')
  status,v=self.call('/cards/QTS-020/versions','POST',{'kind':'延伸新題'})
  self.assertEqual(status,201);self.assertNotEqual(v['card_id'],'QTS-020');self.assertEqual(v['source_card'],'QTS-020');self.assertEqual(v['en'],'');self.assertTrue(v['sources'])
 def test_09_concept_api_and_manager(self):
  status,results=self.call('/cards?q=%E6%94%BE%E9%AC%86')
  self.assertEqual(status,200);self.assertEqual(results['search_mode'],'concept');self.assertTrue(any(v['card_id']=='QTS-022' for v in results['cards']))
  status,results=self.call('/manage?q=%E6%94%BE%E9%AC%86');self.assertEqual(status,200);self.assertTrue(results['versions']);self.assertTrue(all(v['relevance_score']>0 for v in results['versions']))
 def test_10_incomplete_draft_cannot_publish(self):
  with studio.connect() as c:v=studio.revision_record(c,'QTS-001-V01')
  self.assertEqual(self.call('/versions/QTS-001-V01/publish','POST',{'expected_revision':v['latest_revision']})[0],422)
  self.assertEqual(self.call('/ai/recommendations','POST',{})[0],503)

if __name__=='__main__': unittest.main(verbosity=2)
