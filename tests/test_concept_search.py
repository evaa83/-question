import copy, json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio
from concept_search import score, query_concepts

class TranslationSearchTests(unittest.TestCase):
 def setUp(self):
  self.old_db=studio.DB_PATH;self.tmp=tempfile.TemporaryDirectory();studio.DB_PATH=Path(self.tmp.name)/'studio.sqlite3'
  studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed()
 def tearDown(self):studio.DB_PATH=self.old_db;self.tmp.cleanup()
 def test_complete_200_translations_and_idempotence(self):
  self.assertEqual(studio.complete_translations(),180)
  with studio.connect() as c:
   records=[studio.revision_record(c,r[0]) for r in c.execute("SELECT id FROM versions WHERE kind='原題翻譯'")]
   self.assertEqual(len(records),200)
   self.assertTrue(all(v['zh'].strip() and v['en']==v['original_en'] for v in records))
   self.assertEqual(sum(v['state']=='已啟用' for v in records),200)
   count=c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0]
  self.assertEqual(studio.complete_translations(),0)
  with studio.connect() as c:self.assertEqual(c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],count)
 def test_existing_manual_edit_and_snapshot_preserved(self):
  with studio.connect() as c:
   v=studio.revision_record(c,'QTS-001-V01');d={k:copy.deepcopy(v[k]) for k in studio.empty_content(v['en'])};d['zh']='使用者自行翻譯，請保留';rid=studio.add_revision(c,v['id'],d)
   pilot=studio.revision_record(c,'QTS-022-V01');aid=c.execute('INSERT INTO activities(title) VALUES(?)',('舊活動',)).lastrowid
   c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,0)',(aid,pilot['revision_id']))
  studio.complete_translations()
  with studio.connect() as c:
   v=studio.revision_record(c,'QTS-001-V01');self.assertEqual(v['zh'],'使用者自行翻譯，請保留');self.assertEqual(v['state'],'草稿');self.assertEqual(v['revision_id'],rid)
   a=studio.activity(c,aid);self.assertEqual(a['items'][0]['revision_id'],pilot['revision_id']);self.assertEqual(a['items'][0]['card']['zh'],pilot['zh'])
 def test_newly_translated_cards_private_adult_only(self):
  studio.complete_translations()
  with studio.connect() as c:v=studio.revision_record(c,'QTS-001-V01')
  self.assertEqual(v['ages'],['18+']);self.assertEqual(v['rules']['教練一對一']['sharing'],'私下使用')
  self.assertNotIn(v['card_id'],[x['card_id'] for x in studio.search({'ages':['6–9'],'q':'親密'})])
 def test_synonyms_natural_descriptions_english_and_simplified(self):
  studio.complete_translations()
  scenarios=[('放鬆',{'QTS-022','QTS-043','QTS-054','QTS-154','QTS-191'}),('我想聊聊害怕失敗的事',{'QTS-197','QTS-019'}),('work life balance',{'QTS-016'}),('relax',{'QTS-022','QTS-191'}),('压力很大',{'QTS-013','QTS-043'}),('冒牌者症候群',{'QTS-072'}),('工作倦怠',{'QTS-016','QTS-182'}),('不敢拒絕別人',{'QTS-090','QTS-162'}),('想更認識自己的長處',{'QTS-143'})]
  for q,expected in scenarios:
   with self.subTest(q=q):
    found=studio.search({'q':q});ids={v['card_id'] for v in found[:20]}
    self.assertTrue(expected.intersection(ids),(q,[(v['card_id'],v['zh']) for v in found[:20]]))
  self.assertEqual(studio.search({'q':'不存在 xyz999'}),[])
 def test_hard_filters_still_apply_after_concept_expansion(self):
  studio.complete_translations();cards=studio.search(dict(q='放鬆',ages=['6–9'],contexts=['課堂'],max_disclosure='低',sharing='公開分享'))
  self.assertTrue(cards)
  self.assertTrue(all('6–9' in v['ages'] and v['disclosure']=='低' and v['rules']['課堂']['sharing']=='公開分享' for v in cards))
  self.assertEqual(studio.search(dict(q='性生活',ages=['6–9'],contexts=['課堂'])),[])
 def test_precision_ids_rank_and_fuzzy_english(self):
  studio.complete_translations()
  found=studio.search({'q':'QTS-107'});self.assertEqual(len(found),1);self.assertEqual(found[0]['card_id'],'QTS-107')
  self.assertEqual(studio.search({'q':'QTS-999'}),[])
  self.assertEqual(studio.search({'q':'你會採取哪些做法，讓工作與生活保持良好的平衡？'})[0]['card_id'],'QTS-016')
  self.assertTrue(studio.search({'q':'boundries'}))
  self.assertNotIn('性',query_concepts('work life balance'))
 def test_duplicate_source_translation_consistency(self):
  studio.complete_translations()
  with studio.connect() as c:
   a=studio.revision_record(c,'QTS-043-V01');b=studio.revision_record(c,'QTS-056-V01')
   self.assertEqual(a['en'],b['en']);self.assertEqual(a['zh'],b['zh'])

if __name__=='__main__':unittest.main()
