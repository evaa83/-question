import json,tempfile,unittest
from pathlib import Path
import studio,bars_content

class BarsTests(unittest.TestCase):
 def setUp(self):
  self.previous=studio.DB_PATH;self.tmp=tempfile.TemporaryDirectory();studio.DB_PATH=Path(self.tmp.name)/'bars.sqlite3';studio.initialize()
 def tearDown(self):studio.DB_PATH=self.previous;self.tmp.cleanup()
 def apply(self):
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE');return bars_content.apply(c,studio.add_revision,studio.revision_record)
 def test_collection_sources_filters_and_language(self):
  self.assertEqual(self.apply(),{'created':36})
  rows=studio.search({'collection':'bars'});self.assertEqual(len(rows),36)
  self.assertEqual(len({x['research_sources'][0]['id'] for x in rows}),12)
  for v in rows:
   studio.validate_content(v,v['kind']);self.assertLessEqual(len(v['zh']),32)
   self.assertEqual(v['zh'].count('？'),1);self.assertEqual(v['en'].count('?'),1)
   self.assertIn('改編',v['wording_status']);self.assertEqual(v['original_en'],'')
  self.assertEqual(len({v['zh'] for v in rows}),36)
  self.assertTrue(studio.search({'collection':'bars','q':'限制性信念'}))
  self.assertTrue(studio.search({'collection':'bars','stage':'choice'}))
  self.assertFalse(studio.search({'collection':'bars','ages':['6–9']}))
  self.assertFalse(studio.search({'collection':'bars','sharing':'公開分享'}))
 def test_repeat_preserves_manual_edits_and_archive(self):
  self.apply()
  with studio.connect() as c:
   v=studio.revision_record(c,'BARS-001-V01');d=json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(v['revision_id'],)).fetchone()[0]);d['zh']='我自己寫的問題？';rid=studio.add_revision(c,v['id'],d)
   c.execute("UPDATE versions SET state='已封存' WHERE id='BARS-002-V01'")
   before=c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0]
  self.assertEqual(self.apply(),{'created':0})
  with studio.connect() as c:
   self.assertEqual(c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],before)
   self.assertEqual(c.execute("SELECT latest_revision FROM versions WHERE id='BARS-001-V01'").fetchone()[0],rid)
   self.assertEqual(c.execute("SELECT state FROM versions WHERE id='BARS-002-V01'").fetchone()[0],'已封存')
 def test_export_preserves_source_in_snapshot(self):
  self.apply()
  with studio.connect() as c:
   v=studio.revision_record(c,'BARS-020-V01');aid=c.execute('INSERT INTO activities(title) VALUES(?)',('Bars 練習',)).lastrowid
   c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,0)',(aid,v['revision_id']))
   text=studio.export_markdown(studio.activity(c,aid))
   self.assertIn(v['research_sources'][0]['url'],text);self.assertIn('口語改編',text)
   bad=dict(v,research_sources=[dict(title='bad',kind='third party',url='javascript:alert(1)')])
   with self.assertRaises(ValueError):studio.validate_content(bad,v['kind'])
