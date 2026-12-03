import json,tempfile,unittest
from pathlib import Path
import studio
import rewritten
from theme_migration import apply
from themed_content import authored_cards

class ThemesTests(unittest.TestCase):
 def setUp(self):
  self.previous=studio.DB_PATH;self.tmp=tempfile.TemporaryDirectory();studio.DB_PATH=Path(self.tmp.name)/'test.sqlite3'
  studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed();studio.complete_translations()
 def tearDown(self):studio.DB_PATH=self.previous;self.tmp.cleanup()
 def migrate(self):
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE');return apply(c,studio.add_revision,studio.revision_record)
 def test_five_collections_and_full_bilingual_rewrites(self):
  r=self.migrate();self.assertEqual(r,{'rewritten':200,'created':119})
  for key,count in [('self',201),('work',24),('agility',24),('parents',47),('students',24)]:
   with self.subTest(collection=key):self.assertEqual(len(studio.search({'collection':key})),count)
  with studio.connect() as c:
   for source in studio.preview_import()['rows']:
    cid=c.execute('SELECT card_id FROM sources WHERE batch=? AND item=?',(source['batch'],source['item'])).fetchone()[0]
    v=next(x for x in studio.search({'q':cid}) if x['card_id']==cid)
    self.assertEqual(v['kind'],'重新編寫');self.assertTrue(v['zh']);self.assertTrue(v['en']);self.assertNotEqual(v['en'],source['raw']);self.assertNotEqual(v['zh'],studio.translation_entries()[(source['batch'],source['item'])]['zh'])
 def test_migration_repeat_does_not_duplicate_or_reactivate(self):
  self.migrate()
  with studio.connect() as c:
   before=c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0]
   c.execute("UPDATE versions SET state='已封存' WHERE id='WORK-001-V01'")
  self.assertEqual(self.migrate(),{'rewritten':0,'created':0})
  with studio.connect() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],before)
  self.assertFalse(studio.search({'q':'WORK-001'}))
 def test_history_and_activity_snapshots_survive(self):
  with studio.connect() as c:
   v=studio.revision_record(c,'QTS-003-V01');a=c.execute('INSERT INTO activities(title) VALUES(?)',('before rollout',)).lastrowid
   c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,0)',(a,v['revision_id']))
  self.migrate()
  with studio.connect() as c:
   old=studio.activity(c,a)['items'][0]['card'];self.assertEqual(old['en'],v['en']);self.assertEqual(old['zh'],v['zh']);self.assertEqual(old['revision_id'],v['revision_id']);self.assertEqual(old['state'],'已封存')
  self.assertNotEqual(studio.search({'q':'QTS-003'})[0]['revision_id'],v['revision_id'])
 def test_parent_stages_open_emphasis_and_hard_filters(self):
  self.migrate();self.assertEqual(len(studio.search({'collection':'parents','stage':'O'})),18)
  self.assertEqual({v['stage'] for v in studio.search({'collection':'parents'})},{'R','E1','C','O','D','E2'})
  self.assertFalse(studio.search({'collection':'parents','ages':['6–9']}));self.assertFalse(studio.search({'collection':'parents','sharing':'公開分享'}))
  self.assertEqual(studio.search({'collection':'work','stage':'O'}),[])
  self.assertTrue(studio.search({'collection':'parents','stage':'O','q':'信念'}))
 def test_students_age_and_own_english(self):
  self.migrate();self.assertTrue(studio.search({'collection':'students','ages':['13–15']}));self.assertFalse(studio.search({'collection':'students','ages':['6–9']}))
  with studio.connect() as c:
   v=studio.revision_record(c,'STU-001-V01');self.assertEqual(v['original_en'],'');self.assertFalse(v['sources']);self.assertTrue(v['en']);self.assertEqual(v['id'],'STU-001-V01');self.assertIn('新編應用題',studio.citation(v))
   studio.validate_content(v,v['kind'])
 def test_source_archived_by_owner_not_reactivated(self):
  with studio.connect() as c:c.execute("UPDATE versions SET state='已封存' WHERE id='QTS-001-V01'")
  self.migrate();self.assertFalse(studio.search({'q':'QTS-001'}))
if __name__=='__main__':unittest.main()
