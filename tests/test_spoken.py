import json,re,tempfile,unittest
from pathlib import Path
import studio,spoken_content
from theme_migration import apply as themes
from spoken_migration import apply as spoken

class SpokenQualityTests(unittest.TestCase):
 def setUp(self):
  self.previous=studio.DB_PATH;self.tmp=tempfile.TemporaryDirectory();studio.DB_PATH=Path(self.tmp.name)/'qa.sqlite3'
  studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed();studio.complete_translations()
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE');themes(c,studio.add_revision,studio.revision_record)
 def tearDown(self):studio.DB_PATH=self.previous;self.tmp.cleanup()
 def apply(self):
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE');return spoken(c,studio.add_revision,studio.revision_record)
 def test_all_active_versions_reviewed_once(self):
  self.assertEqual(self.apply(),{'updated':321,'skipped':[]})
  with studio.connect() as c:
   all_cards=[studio.revision_record(c,x[0]) for x in c.execute("SELECT id FROM versions WHERE state='已啟用'")]
   count=c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0]
  self.assertEqual(len(all_cards),321)
  for v in all_cards:
   with self.subTest(version=v['id']):
    self.assertEqual(v.get('language_qa'),'spoken-v1');self.assertLessEqual(len(v['zh']),32);self.assertEqual(v['zh'].count('？'),1);self.assertEqual(v['en'].count('?'),1)
    self.assertLessEqual(len(v['en'].split()),23)
    self.assertFalse(any(x in v['zh'] for x in ['衡量的尺','內在天氣','觀察者的位置','可被觀察','縮小了夥伴的選擇空間','重組信念']))
    studio.validate_content(v,v['kind'])
    for f in v['followups']:self.assertEqual(f['zh'].count('？'),1);self.assertEqual(f['en'].count('?'),1)
  self.assertEqual(self.apply(),{'updated':0,'skipped':[]})
  with studio.connect() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],count)
 def test_secondary_question_is_separate_from_main(self):
  self.apply()
  v=studio.search({'q':'QTS-126'})[0] # strengths and weaknesses, source batch 5 item 20
  self.assertEqual(v['zh'],'你最大的優點是什麼？');self.assertEqual(v['followups'][0]['zh'],'你最想改善哪個弱點？')
  self.assertNotIn('弱點',v['zh'])
  with studio.connect() as c:
   a=c.execute('INSERT INTO activities(title) VALUES(?)',('口語版活動',)).lastrowid
   c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,0)',(a,v['revision_id']))
   output=studio.export_markdown(studio.activity(c,a))
  self.assertIn('### 需要時再追問',output);self.assertIn('你最大的優點是什麼？',output)
 def test_existing_activity_keeps_old_main_and_english(self):
  old=studio.search({'q':'PAR-O-016'})[0]
  with studio.connect() as c:
   a=c.execute('INSERT INTO activities(title) VALUES(?)',('舊活動',)).lastrowid
   c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,0)',(a,old['revision_id']))
  self.apply()
  with studio.connect() as c:
   saved=studio.activity(c,a)['items'][0]['card'];self.assertEqual(saved['zh'],old['zh']);self.assertEqual(saved['en'],old['en']);self.assertEqual(saved['revision_id'],old['revision_id'])
  current=studio.search({'q':'PAR-O-016'})[0];self.assertEqual(current['zh'],'除了成績，你還看見孩子哪些本領？');self.assertNotEqual(current['revision_id'],old['revision_id'])
  self.assertEqual(current['stage'],old['stage']);self.assertEqual(current['ages'],old['ages']);self.assertEqual(current['rules'],old['rules'])
 def test_unpublished_and_manual_edits_are_protected(self):
  with studio.connect() as c:
   v=studio.revision_record(c,'WORK-001-V01');d=json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(v['revision_id'],)).fetchone()[0]);d['zh']='使用者正在編輯的題目？';rid=studio.add_revision(c,v['id'],d)
   v2=studio.revision_record(c,'WORK-002-V01');d2=json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(v2['revision_id'],)).fetchone()[0]);d2['zh']='使用者自己寫好的題目？';rid2=studio.add_revision(c,v2['id'],d2);c.execute('UPDATE versions SET active_revision=? WHERE id=?',(rid2,v2['id']))
  result=self.apply();self.assertEqual(result['updated'],319);self.assertEqual(len(result['skipped']),2)
  with studio.connect() as c:
   self.assertEqual(c.execute('SELECT latest_revision FROM versions WHERE id=?',('WORK-001-V01',)).fetchone()[0],rid)
   self.assertEqual(studio.revision_record(c,'WORK-002-V01')['zh'],'使用者自己寫好的題目？')
 def test_collections_stage_filters_and_new_english_survive(self):
  self.apply();self.assertEqual(len(studio.search({'collection':'parents','stage':'O'})),18)
  self.assertEqual(len(studio.search({'collection':'students'})),24)
  self.assertFalse(studio.search({'collection':'parents','ages':['6–9']}))
  with studio.connect() as c:
   for r in studio.preview_import()['rows']:
    source=c.execute('SELECT card_id FROM sources WHERE batch=? AND item=?',(r['batch'],r['item'])).fetchone()
    active=[studio.revision_record(c,v[0]) for v in c.execute("SELECT id FROM versions WHERE card_id=? AND state='已啟用'",(source[0],))]
    self.assertTrue(all(studio.norm(v['en'])!=studio.norm(r['raw']) for v in active))

if __name__=='__main__':unittest.main()
