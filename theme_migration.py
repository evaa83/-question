"""Reversible theme-content rollout. All previous revisions are retained."""
import json
from themed_content import authored_cards
from rewritten import entries

def apply(c,add_revision,revision_record):
 c.execute('CREATE TABLE IF NOT EXISTS content_updates(key TEXT PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)')
 if c.execute("SELECT 1 FROM content_updates WHERE key='themes-v1'").fetchone():return dict(rewritten=0,created=0)
 original=entries();done=0;created=0
 for row in c.execute('SELECT * FROM cards WHERE id LIKE ? ORDER BY id',('QTS-%',)).fetchall():
  source=c.execute('SELECT batch,item FROM sources WHERE card_id=? ORDER BY batch,item LIMIT 1',(row['id'],)).fetchone()
  if not source or row['archived']:continue
  word=original[(source['batch'],source['item'])]
  base=revision_record(c,row['id']+'-V01')
  if not base:continue
  no=c.execute('SELECT COUNT(*) FROM versions WHERE card_id=?',(row['id'],)).fetchone()[0]+1;vid=row['id']+'-V%02d'%no
  # A separate version avoids changing history, English provenance or user edits.
  c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,row['id'],'重新編寫'))
  content={k:v for k,v in base.items() if k in ['ages','contexts','purpose','disclosure','topics','pilot','note','rules']}
  content.update(word,collections=['self'],stage='',framework='',source_title='自我探索｜重新編寫',rewrite_of=base['id'],editorial_note='保留反思意圖的重新表述；不是原牌組授權或法律審核的聲明。')
  rid=add_revision(c,vid,content)
  # Only replace the active translation default; independently archived originals stay archived.
  if base['state']=='已啟用':
   c.execute("UPDATE versions SET state='已啟用',active_revision=? WHERE id=?",(rid,vid))
  c.execute("UPDATE versions SET state='已封存' WHERE id=?",(base['id'],));done+=1
  # Existing child wording gets its own new bilingual rewrite, without adult labels.
  for old in c.execute("SELECT id FROM versions WHERE card_id=? AND kind='同義改寫' AND state='已啟用'",(row['id'],)).fetchall():
   v=revision_record(c,old['id'])
   if old['id']=='QTS-107-V02':
    n=c.execute('SELECT COUNT(*) FROM versions WHERE card_id=?',(row['id'],)).fetchone()[0]+1;new_id=row['id']+'-V%02d'%n
    c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(new_id,row['id'],'重新編寫'))
    d={k:v[k] for k in content if k in v};d.update(zh='如果你和同學想法不一樣，你通常會怎麼回應？',en='When you and a classmate see things differently, how do you usually respond?',collections=['self'],stage='',framework='',source_title='自我探索｜兒童改寫',rewrite_of=old['id'])
    r=add_revision(c,new_id,d);c.execute("UPDATE versions SET state='已啟用',active_revision=? WHERE id=?",(r,new_id));c.execute("UPDATE versions SET state='已封存' WHERE id=?",(old['id'],))
 for x in authored_cards():
  cid=x['id'];vid=cid+'-V01'
  if c.execute('SELECT 1 FROM cards WHERE id=?',(cid,)).fetchone():continue
  c.execute('INSERT INTO cards(id,original_en) VALUES(?,?)',(cid,''));c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,cid,'新編應用題'))
  collection=x['collections'][0]
  contexts={'work':['團隊工作坊','主管一對一'],'agility':['個人書寫','教練一對一'],'parents':['個人書寫','教練一對一'],'students':['課堂','個人書寫','教練一對一']}[collection]
  disclosure='低' if collection in ('work','students') else '中'
  # Work questions about blame, workload or power require voluntary sharing.
  sharing='自願分享' if collection in ('work','students') else '私下使用'
  ages=['13–15','16–17','18+'] if collection=='students' else ['18+']
  d=dict(x,ages=ages,contexts=contexts,purpose='釐清價值' if collection in ('parents','agility') else '回顧經驗',disclosure=disclosure,pilot=True,note='可選擇跳題或先寫後談；不要求揭露他人身分。適用條件為初步編輯標記。',rules={ctx:dict(sharing=sharing,trust=True,note='先說明可自由跳題，不作評分或績效判斷。') for ctx in contexts})
  if collection=='parents':d['note']='供家長反思自己的反應，不要求孩子承擔家長情緒。先看現實處境與安全需要；情緒強烈時可暫停，不強迫找出創傷或恐懼。'
  if collection=='students':d['note']='供 13 歲以上學生探索，答案不作能力或職涯定論；可跳過、以假設情境回答，分享完全自願。'
  rid=add_revision(c,vid,d);c.execute("UPDATE versions SET state='已啟用',active_revision=? WHERE id=?",(rid,vid));created+=1
 c.execute("INSERT INTO content_updates(key) VALUES('themes-v1')")
 c.execute("INSERT INTO audit(action,target) VALUES('themes_rollout','themes-v1')")
 return dict(rewritten=done,created=created)
