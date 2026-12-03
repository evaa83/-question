"""Publish a spoken-language editorial revision without changing saved activities."""
import json
from spoken_content import entries,authored_entries,EXTRA
from rewritten import entries as old_self
from themed_content import authored_cards

KEY='spoken-questions-v1'
def apply(c,add_revision,revision_record):
 c.execute('CREATE TABLE IF NOT EXISTS content_updates(key TEXT PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)')
 if c.execute('SELECT 1 FROM content_updates WHERE key=?',(KEY,)).fetchone():return refine(c,add_revision,revision_record)
 new_self=entries();old_source=old_self();new_other=authored_entries();old_other={v['id']:v for v in authored_cards()}
 report=dict(updated=0,skipped=[])
 for row in c.execute("SELECT * FROM versions WHERE state='已啟用' ORDER BY id").fetchall():
  v=revision_record(c,row['id']);cid=v['card_id'];replacement=None;expected=None
  if cid in new_other:replacement=new_other[cid];expected=old_other[cid]
  elif row['id'] in EXTRA:
   replacement=EXTRA[row['id']]
   if cid=='EXT-001':expected=dict(zh='如果可以體驗一種工作，你想試試看什麼？為什麼？',en='If you could try a job for a day, what would you choose and why?')
   else:expected=dict(zh='如果你和同學想法不一樣，你通常會怎麼回應？',en='When you and a classmate see things differently, how do you usually respond?')
  elif v['kind']=='重新編寫' and v.get('rewrite_of','').endswith('-V01') and v['sources']:
   source=v['sources'][0];key=(source['batch'],source['item']);replacement=new_self.get(key);expected=old_source.get(key)
  if not replacement:continue
  if row['latest_revision']!=row['active_revision']:
   report['skipped'].append(dict(version=row['id'],reason='有尚未發布的編輯'));continue
  if expected and (v['zh']!=expected['zh'] or v['en']!=expected['en']):
   report['skipped'].append(dict(version=row['id'],reason='已有不同於原稿的編輯，保留人工修改'));continue
  content=json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(row['active_revision'],)).fetchone()[0])
  content.update(replacement,language_qa='spoken-v1')
  rid=add_revision(c,row['id'],content)
  c.execute('UPDATE versions SET active_revision=? WHERE id=?',(rid,row['id']))
  c.execute('INSERT INTO audit(action,target) VALUES(?,?)',('spoken_editorial_revision',row['id']))
  report['updated']+=1
 c.execute('INSERT INTO content_updates(key) VALUES(?)',(KEY,))
 return report


def refine(c,add_revision,revision_record):
 # Two wording fixes from browser readback; exact guards protect later user edits.
 previous={
 'PAR-O-001':('你心裡的「好父母一定要」，是誰說的？','Where did your rule about what good parents must do come from?'),
 'PAR-C-003':('這份害怕，讓你想起以前的哪件事？','Does this fear remind you of something from your past?'),
 'PAR-O-011':('這個規矩，是孩子現在需要的嗎？','Is this rule what your child needs now?'),
 }
 targets=authored_entries();count=0
 for cid,expected in previous.items():
  vid=cid+'-V01';v=revision_record(c,vid)
  if not v or v['state']!='已啟用' or v['active_revision']!=v['latest_revision']:continue
  if (v['zh'],v['en'])!=expected or v.get('language_qa')!='spoken-v1':continue
  if cid=='PAR-O-011' and v.get('followups')!=[dict(zh='還是你從小就被這樣要求？',en='Or were you expected to follow it growing up?')]:continue
  content=json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(v['active_revision'],)).fetchone()[0]);content.update(targets[cid])
  rid=add_revision(c,vid,content);c.execute('UPDATE versions SET active_revision=? WHERE id=?',(rid,vid));c.execute('INSERT INTO audit(action,target) VALUES(?,?)',('spoken_editorial_refinement',vid));count+=1
 return dict(updated=count,skipped=[])
