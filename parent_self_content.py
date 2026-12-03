"""Original, first-person RECODE prompts; research notes in docs/parent-self-research.md."""
GROUPS = [
('R','看見反應','情緒,自我認識', '''我現在最明顯的感受是什麼？|What am I feeling most strongly right now?
我剛才說了哪句話？|What did I just say?
我是從哪一刻開始急起來的？|When did I start feeling rushed?'''),
('E1','探索需要','需求,自我照顧', '''我現在最需要什麼？|What do I need most right now?
我希望孩子懂我哪一點？|What do I wish my child understood about me?
除了等孩子配合，我能向誰求助？|Who could I ask for help instead of waiting for my child to cooperate?'''),
('C','釐清想法','恐懼,信念,自我認識', '''如果孩子沒照做，我最怕什麼？|What am I most afraid of if my child does not do this?
我心裡正認定哪件事一定會發生？|What am I assuming will definitely happen?
這個擔心，有哪些是我親眼看到的？|Which parts of this worry have I actually seen?'''),
('O','找其他解釋','信念,想像,同理心', '''除了我想到的原因，還可能是什麼？|What other reason could there be besides the one I have in mind?
孩子可能遇到了什麼困難？|What difficulty might my child be facing?
我還需要知道什麼，才好下判斷？|What else do I need to know before making a judgment?'''),
('O','檢查原本的信念','信念,控制,價值觀', '''我為什麼覺得這件事非這樣不可？|Why do I think this has to be done this way?
這個想法，有沒有不適用的時候？|When might this belief not apply?
我也相信哪些不同的教養方式？|What other approaches to parenting do I also believe in?'''),
('O','找曾經順利的例外','信任,回顧,信念', '''我們有沒有一次沒吵起來？|Was there a time when we did not end up arguing?
那一次，我做了什麼不一樣的事？|What did I do differently that time?
那次經驗，讓我對孩子多了什麼認識？|What did that experience help me learn about my child?'''),
('O','換個角度看','同理心,想像,信念', '''如果我是孩子，我會怎麼看這件事？|If I were my child, how would I see this?
我欣賞的家長，可能會怎麼看？|How might a parent I admire see this?
如果不用「不聽話」，我會怎麼形容？|How would I describe this without saying my child is disobedient?'''),
('O','想像期待的互動','想像,溝通,關係', '''如果我們已經能好好談，我會怎麼開口？|If we could already talk calmly, how would I begin?
如果我已經比較安心，我會少做什麼？|If I already felt more at ease, what would I do less of?
如果我已經能信任孩子，我會怎麼回應？|If I could already trust my child, how would I respond?'''),
('O','容許還沒確定','信念,界線,選擇', '''有哪些事，我現在還不能確定？|What am I still unsure about?
除了全管或不管，還有什麼做法？|What could I do besides controlling everything or doing nothing?
我能不能先聽完，再決定怎麼做？|Could I listen first and decide what to do afterward?'''),
('D','選一個做法','行動,溝通,選擇', '''我今天想先試哪個不同的做法？|What different approach would I like to try today?
下次想催促時，我想先說哪句話？|What would I like to say first next time I feel like rushing my child?
我想和孩子一起訂哪個約定？|What agreement would I like to make with my child?'''),
('E2','回到生活練習','習慣,回顧,支持', '''今天有哪一刻，我的回應不一樣了？|When did I respond differently today?
如果又忍不住大聲說話，我想怎麼補救？|If I raise my voice again, how would I like to repair things?
誰能陪我練習這個新做法？|Who could support me as I practice this new approach?'''),
]

def cards():
 counters={}
 for stage,group,topics,lines in GROUPS:
  for line in lines.splitlines():
   counters[stage]=counters.get(stage,0)+1
   zh,en=line.split('|')
   yield dict(id='PSELF-%s-%03d'%(stage,counters[stage]),zh=zh,en=en,collections=['parents'],stage=stage,framework='RECODE',source_title='家長問自己｜'+group,topics=['家長問自己',group]+topics.split(','),followups=[],ages=['18+'],contexts=['個人書寫','教練一對一'],purpose='釐清價值',disclosure='中',pilot=True,language_qa='spoken-v1',note='一次選一題即可。想不到答案可以跳過；例外不一定存在，換個角度也可以保留原來的判斷。期待情境是想像練習，不要求孩子照著演。',rules={ctx:dict(sharing='私下使用',trust=True,note='供家長自問，不要求孩子回答或安撫家長。') for ctx in ['個人書寫','教練一對一']})

def apply(c,add_revision,revision_record):
 """Add new identities only. Never replace existing questions or user edits."""
 created=0
 for item in cards():
  d=dict(item);cid=d.pop('id');vid=cid+'-V01'
  if c.execute('SELECT 1 FROM cards WHERE id=?',(cid,)).fetchone():continue
  c.execute('INSERT INTO cards(id,original_en) VALUES(?,?)',(cid,''))
  c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,cid,'新編應用題'))
  rid=add_revision(c,vid,d)
  c.execute("UPDATE versions SET state='已啟用',active_revision=? WHERE id=?",(rid,vid));created+=1
 if created:c.execute("INSERT INTO audit(action,target) VALUES('parent_self_rollout','parent-self-v1')")
 return dict(created=created)
