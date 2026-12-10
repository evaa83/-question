#!/usr/bin/env python3
"""Question Card Studio: dependency-free, loopback-only local application."""
import argparse, hashlib, json, os, re, secrets, sqlite3, unicodedata
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote
from http.cookies import SimpleCookie
from seed import PILOT, AGES, CONTEXTS, PURPOSES, SHARING
from catalog import entries as translation_entries
from concept_search import score as concept_score
from themed_content import COLLECTIONS, RECODE_STAGES, EA_STAGES, RECODE_GUIDES
from bars_content import BARS_STAGES
from local_auth import Auth, TTL
ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / 'data/studio.sqlite3'
DATABASE_URL = None
DECK = 'AEPENTON《200 Questions to self》'
LEVELS = {'低':1,'中':2,'高':3}

def norm(s): return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def dump(o): return json.dumps(o, ensure_ascii=False)
def connect():
 if DATABASE_URL:
  from database import Postgres
  return Postgres(DATABASE_URL)
 c=sqlite3.connect(str(DB_PATH),timeout=15); c.row_factory=sqlite3.Row
 c.execute('PRAGMA foreign_keys=ON'); return c

def initialize():
 if not DATABASE_URL:DB_PATH.parent.mkdir(exist_ok=True)
 with connect() as c:
  if DATABASE_URL:c.execute('BEGIN IMMEDIATE')
  c.executescript('''
  PRAGMA journal_mode=WAL;
  CREATE TABLE IF NOT EXISTS cards(id TEXT PRIMARY KEY, original_en TEXT NOT NULL, source_card TEXT REFERENCES cards(id), archived INTEGER NOT NULL DEFAULT 0);
  CREATE TABLE IF NOT EXISTS versions(id TEXT PRIMARY KEY, card_id TEXT NOT NULL REFERENCES cards(id), kind TEXT NOT NULL, state TEXT NOT NULL DEFAULT '草稿', active_revision INTEGER, latest_revision INTEGER);
  CREATE TABLE IF NOT EXISTS revisions(id INTEGER PRIMARY KEY, version_id TEXT NOT NULL REFERENCES versions(id), number INTEGER NOT NULL, content TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(version_id,number));
  CREATE TABLE IF NOT EXISTS sources(batch INTEGER, item INTEGER, card_id TEXT NOT NULL REFERENCES cards(id), raw TEXT NOT NULL, photo TEXT NOT NULL, markdown TEXT NOT NULL, PRIMARY KEY(batch,item));
  CREATE TABLE IF NOT EXISTS imports(id TEXT PRIMARY KEY, preview TEXT NOT NULL, committed INTEGER DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS activities(id INTEGER PRIMARY KEY, title TEXT NOT NULL, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
  CREATE TABLE IF NOT EXISTS activity_items(id INTEGER PRIMARY KEY, activity_id INTEGER NOT NULL REFERENCES activities(id), revision_id INTEGER NOT NULL REFERENCES revisions(id), position INTEGER NOT NULL, note TEXT NOT NULL DEFAULT '');
  CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, action TEXT NOT NULL, target TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
  ''')

def preview_import():
 m=json.loads((ROOT/'assets/source-manifest.json').read_text()); batches=[]; rows=[]; errors=[]
 for b in m['batches']:
  path=ROOT/'assets'/b['markdown']; text=path.read_text()
  found=re.findall(r'^([0-9]+)\.\s+(.+)$',text,re.M)
  if not text.startswith('# Questions to self'): errors.append('第 %s 批標題不正確'%b['batch'])
  if len(found)!=b['question_count'] or [int(x[0]) for x in found]!=list(range(1,b['question_count']+1)): errors.append('第 %s 批題數或編號不符'%b['batch'])
  if not (ROOT/'assets'/b['photo']).is_file(): errors.append('照片不存在：'+b['photo'])
  batches.append({'batch':b['batch'],'expected':b['question_count'],'count':len(found)})
  for n,t in found: rows.append({'batch':b['batch'],'item':int(n),'raw':t,'photo':b['photo'],'markdown':b['markdown']})
 groups={}
 for r in rows: groups.setdefault(norm(r['raw']),[]).append({'batch':r['batch'],'item':r['item']})
 duplicates=[{'text':k,'occurrences':v} for k,v in groups.items() if len(v)>1]
 payload={'batches':batches,'rows':rows,'total':len(rows),'errors':errors,'duplicates':duplicates,'cover_count':0}
 payload['digest']=hashlib.sha256(dump(payload).encode()).hexdigest()
 return payload

def add_revision(c,vid,content):
 content=dict(content)
 for key in ('id','card_id','kind','state','active_revision','latest_revision','original_en','source_card','archived','revision_id','revision_no','created_at','sources'):
  content.pop(key,None)
 card=c.execute('SELECT cards.id,cards.source_card FROM cards JOIN versions ON cards.id=versions.card_id WHERE versions.id=?',(vid,)).fetchone()
 if card:
  source_id=card['source_card'] or card['id']
  content['_sources']=[dict(x) for x in c.execute('SELECT * FROM sources WHERE card_id=? ORDER BY batch,item',(source_id,))]
 no=c.execute('SELECT COALESCE(MAX(number),0)+1 FROM revisions WHERE version_id=?',(vid,)).fetchone()[0]
 rid=c.execute('INSERT INTO revisions(version_id,number,content) VALUES(?,?,?)',(vid,no,dump(content))).lastrowid
 c.execute('UPDATE versions SET latest_revision=? WHERE id=?',(rid,vid)); return rid

def empty_content(en): return dict(zh='',en=en,ages=[],contexts=[],purpose='',topics=[],disclosure='低',pilot=False,note='',rules={})

def commit_import(payload):
 if payload['errors']: raise ValueError('匯入檢查未通過')
 if payload['digest']!=preview_import()['digest']: raise ValueError('來源已變更，請重新預覽')
 inserted=0; changes=[]
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  for i,r in enumerate(payload['rows'],1):
   old=c.execute('SELECT raw FROM sources WHERE batch=? AND item=?',(r['batch'],r['item'])).fetchone()
   if old:
    if old['raw']!=r['raw']: changes.append({'batch':r['batch'],'item':r['item'],'message':'原文異動，尚未覆寫，請人工核對'})
    continue
   cid='QTS-%03d'%i; vid=cid+'-V01'
   c.execute('INSERT INTO cards(id,original_en) VALUES(?,?)',(cid,r['raw']))
   c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,cid,'原題翻譯'))
   add_revision(c,vid,empty_content(r['raw']))
   c.execute('INSERT INTO sources VALUES(?,?,?,?,?,?)',(r['batch'],r['item'],cid,r['raw'],r['photo'],r['markdown'])); inserted+=1
  c.execute('UPDATE imports SET committed=1 WHERE id=?',(payload['digest'],))
  c.execute('INSERT INTO audit(action,target) VALUES(?,?)',('import',payload['digest']))
 return {'inserted':inserted,'unchanged':len(payload['rows'])-inserted,'pending_corrections':changes}

def pilot_seed():
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  for b,n,zh,topics,purpose,level,ages,contexts in PILOT:
   s=c.execute('SELECT card_id FROM sources WHERE batch=? AND item=?',(b,n)).fetchone()
   if not s: continue
   cid=s[0]; vid=cid+'-V01'; v=c.execute('SELECT * FROM versions WHERE id=?',(vid,)).fetchone()
   old=json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(v['latest_revision'],)).fetchone()[0])
   if old['zh']: continue
   en=c.execute('SELECT original_en FROM cards WHERE id=?',(cid,)).fetchone()[0]
   content=dict(zh=zh,en=en,topics=topics,purpose=purpose,disclosure=level,ages=ages,contexts=contexts,pilot=True,note='本機試標，翻譯與適用條件尚待人工核對；可自由跳題。',rules={x:{'sharing':'公開分享' if level=='低' else '私下使用' if level=='高' else '自願分享','trust':level!='低','note':''} for x in contexts})
   rid=add_revision(c,vid,content); c.execute("UPDATE versions SET active_revision=?, state='已啟用' WHERE id=?",(rid,vid))
  # Same-meaning child adaptation and independently identified inspired question.
  src=c.execute('SELECT card_id FROM sources WHERE batch=5 AND item=1').fetchone()
  if src:
   cid=src[0]; vid=cid+'-V02'
   if not c.execute('SELECT 1 FROM versions WHERE id=?',(vid,)).fetchone():
    c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,cid,'同義改寫'))
    en=c.execute('SELECT original_en FROM cards WHERE id=?',(cid,)).fetchone()[0]
    content=dict(zh='和同學意見不同的時候，你通常會怎麼做？',en=en,ages=AGES[:2],contexts=['課堂','親子對話'],purpose='回顧經驗',topics=['衝突','友誼'],disclosure='低',pilot=True,note='先用小情境練習，不要求說出同學姓名；可選擇跳過。',rules={x:dict(sharing='公開分享',trust=False,note='') for x in ['課堂','親子對話']})
    rid=add_revision(c,vid,content); c.execute("UPDATE versions SET active_revision=?,state='已啟用' WHERE id=?",(rid,vid))
  src=c.execute('SELECT card_id FROM sources WHERE batch=1 AND item=20').fetchone()
  if src and not c.execute("SELECT 1 FROM cards WHERE id='EXT-001'").fetchone():
   cid='EXT-001'; vid=cid+'-V01'; c.execute('INSERT INTO cards(id,original_en,source_card) VALUES(?,?,?)',(cid,'',src[0]))
   c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,cid,'延伸新題'))
   content=dict(zh='如果可以體驗一種工作，你想試試看什麼？為什麼？',en='If you could try a job for a day, what would you choose and why?',ages=AGES[:2],contexts=['課堂','親子對話'],purpose='釐清價值',topics=['職涯','想像'],disclosure='低',pilot=True,note='可以從感興趣的活動開始，不要求選定未來職業。',rules={x:dict(sharing='公開分享',trust=False,note='') for x in ['課堂','親子對話']})
   rid=add_revision(c,vid,content); c.execute("UPDATE versions SET active_revision=?,state='已啟用' WHERE id=?",(rid,vid))

def complete_translations():
 """Fill missing source translations only; never overwrite edits or unarchive cards.
 Untouched imported drafts become adult/private local-search versions. Existing
 active revisions and activities remain immutable. Explicit --translate-all only.
 """
 catalog=translation_entries(); source_rows=preview_import()['rows']
 if set(catalog)!={(r['batch'],r['item']) for r in source_rows}: raise ValueError('翻譯來源與匯入筆數不符')
 by_text={norm(r['raw']):catalog[(r['batch'],r['item'])] for r in source_rows}
 changed=0
 with connect() as c:
  c.execute('BEGIN IMMEDIATE')
  for v in c.execute("SELECT versions.*, cards.original_en, cards.archived FROM versions JOIN cards ON cards.id=versions.card_id WHERE versions.kind='原題翻譯'").fetchall():
   row=c.execute('SELECT content,number FROM revisions WHERE id=?',(v['latest_revision'],)).fetchone()
   old=json.loads(row['content']); entry=by_text.get(norm(v['original_en']))
   if not entry or old['zh'].strip(): continue
   untouched=(row['number']==1 and all(old.get(k)==value for k,value in empty_content(v['original_en']).items()))
   content=dict(old,zh=entry['zh'])
   if untouched:
    topics=entry['topics']; private_sensitive=bool(set(topics)&{'性','創傷','隱私','成癮','操控','自我破壞','失落'})
    content.update(topics=topics,ages=['18+'],contexts=['個人書寫','教練一對一'],purpose='回顧經驗',disclosure='高' if private_sensitive else '中',pilot=True,note='繁中翻譯已完成；適用條件為初步標記。預設供成人私下反思，兒童適用性尚未評估；可跳題、不必揭露不願分享的細節。',rules={x:dict(sharing='私下使用',trust=True,note='先確認對方願意談論此題。') for x in ['個人書寫','教練一對一']})
   rid=add_revision(c,v['id'],content)
   if untouched and v['state']=='草稿' and not v['archived']:
    c.execute("UPDATE versions SET state='已啟用',active_revision=? WHERE id=?",(rid,v['id']))
   c.execute('INSERT INTO audit(action,target) VALUES(?,?)',('complete_translation',v['id'])); changed+=1
 return changed

def revision_record(c,vid,rid=None,cache=None):
 if cache is not None:
  v=cache['versions'].get(vid)
  r=cache['revisions'].get((rid or v['active_revision'] or v['latest_revision']) if v else None)
 else:
  v=c.execute('SELECT v.*,c.original_en,c.source_card,c.archived FROM versions v JOIN cards c ON c.id=v.card_id WHERE v.id=?',(vid,)).fetchone()
  rid=rid or v['active_revision'] or v['latest_revision'] if v else None
  r=c.execute('SELECT * FROM revisions WHERE id=? AND version_id=?',(rid,vid)).fetchone() if v else None
 if not v or not r or r['version_id']!=vid: return None
 rid=r['id']
 result=dict(v); result.update(json.loads(r['content'])); result.update(revision_id=rid,revision_no=r['number'],created_at=r['created_at'])
 source_id=v['source_card'] or v['card_id']
 result['sources']=[dict(s) for s in (cache['sources'].get(source_id,[]) if cache is not None else c.execute('SELECT * FROM sources WHERE card_id=? ORDER BY batch,item',(source_id,)))]
 if not result['sources']:
  result['sources']=result.get('_sources',[])
  if not result['sources'] and v['archived']:
   result['sources']=[dict(s) for s in (cache['raw_sources'].get(v['original_en'],[]) if cache is not None else c.execute('SELECT * FROM sources WHERE raw=? ORDER BY batch,item',(v['original_en'],)))]
 if v['kind']=='原題翻譯':
  result['search_concepts']=sorted({tag for x in result['sources'] for tag in translation_entries().get((x['batch'],x['item']),{}).get('topics',[])})
 result.setdefault('collections',['self'] if result['card_id'].startswith(('QTS-','EXT-')) else [])
 result.setdefault('stage','')
 result.setdefault('source_title',DECK)
 return result

def matches(v,f):
 if v['state']!='已啟用' or v['archived']: return False
 for key in ('ages','contexts','topics'):
  values=f.get(key,[])
  if values:
   if key=='ages' and f.get('age_match')=='all':
    if not set(values).issubset(v[key]): return False
   elif not set(values).intersection(v[key]): return False
 if f.get('collection') and f['collection'] not in v.get('collections',[]): return False
 if f.get('stage') and f['stage']!=v.get('stage',''): return False
 if f.get('purpose') and f['purpose']!=v['purpose']: return False
 if f.get('max_disclosure') and LEVELS[v['disclosure']]>LEVELS.get(f['max_disclosure'],0): return False
 if f.get('sharing'):
  eligible=set(f.get('contexts') or v['contexts']).intersection(v['contexts'])
  if not any(v['rules'].get(x,{}).get('sharing')==f['sharing'] for x in eligible): return False
 return True

def library_records():
 # One request-local snapshot avoids thousands of remote SQL round trips; no stale global cache.
 with connect() as c:
  c.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY' if DATABASE_URL else 'BEGIN')
  cache={'versions':{v['id']:v for v in c.execute('SELECT v.*,c.original_en,c.source_card,c.archived FROM versions v JOIN cards c ON c.id=v.card_id ORDER BY v.card_id,v.id')},'revisions':{},'sources':{},'raw_sources':{}}
  cache['revisions']={r['id']:r for r in c.execute('SELECT r.* FROM revisions r JOIN versions v ON r.id=COALESCE(v.active_revision,v.latest_revision)')}
  for s in c.execute('SELECT * FROM sources ORDER BY batch,item'):
   cache['sources'].setdefault(s['card_id'],[]).append(s);cache['raw_sources'].setdefault(s['raw'],[]).append(s)
  return [revision_record(c,vid,cache=cache) for vid in cache['versions']]

def search(f,values=None):
  values=library_records() if values is None else values
  selected={}; query=f.get('q','')
  for v in values:
   if not matches(v,f): continue
   score=concept_score(v,query)
   if score<=0: continue
   v['relevance_score']=score
   priority=(len(v['ages']) if f.get('ages') else 100,-score,v['id'])
   if v['card_id'] not in selected or priority<selected[v['card_id']][0]: selected[v['card_id']]=(priority,v)
  return sorted([x[1] for x in selected.values()],key=lambda v:(-v['relevance_score'],v['card_id']))


def validate_content(d,kind):
 if not isinstance(d,dict): raise ValueError('內容格式不正確')
 if not isinstance(d.get('zh'),str) or len(d['zh'])>4000: raise ValueError('繁中問句格式不正確')
 if not isinstance(d.get('en'),str) or len(d['en'])>4000: raise ValueError('英文問句格式不正確')
 for key,allowed in [('ages',AGES),('contexts',CONTEXTS)]:
  if not isinstance(d.get(key),list) or not set(d[key]).issubset(allowed): raise ValueError('年齡或情境格式不正確')
 if d.get('disclosure') not in LEVELS: raise ValueError('揭露程度不正確')
 if d.get('purpose') not in PURPOSES+['']: raise ValueError('提問目的不正確')
 if not isinstance(d.get('topics'),list) or len(d['topics'])>10 or any(not isinstance(x,str) or len(x)>50 for x in d['topics']): raise ValueError('主題格式不正確')
 if not isinstance(d.get('rules'),dict) or any(not isinstance(r,dict) or r.get('sharing') not in SHARING for r in d['rules'].values()): raise ValueError('分享條件不正確')
 if 'followups' in d and (not isinstance(d['followups'],list) or len(d['followups'])>5 or any(not isinstance(x,dict) or not isinstance(x.get('zh'),str) or not isinstance(x.get('en'),str) or len(x['zh'])>500 or len(x['en'])>1000 for x in d['followups'])): raise ValueError('追問格式不正確')
 if 'research_sources' in d:
  refs=d['research_sources']
  if not isinstance(refs,list) or len(refs)>16:raise ValueError('參考來源格式不正確')
  for ref in refs:
   if not isinstance(ref,dict) or any(not isinstance(ref.get(k),str) or len(ref[k])>4000 for k in ('title','url','kind')):raise ValueError('參考來源格式不正確')
   parsed=urlparse(ref['url'])
   if parsed.scheme!='https' or not parsed.netloc or any(ch in ref['url'] for ch in '\r\n'):raise ValueError('參考來源須為 HTTPS 網頁')
 if 'collections' in d and (not isinstance(d['collections'],list) or not set(d['collections']).issubset({x['id'] for x in COLLECTIONS})): raise ValueError('提問主題不正確')
 if not isinstance(d.get('note',''),str) or len(d.get('note',''))>5000: raise ValueError('備註過長')

def complete(d):
 return all([d['zh'].strip(),d['en'].strip(),d['ages'],d['contexts'],d['purpose'],all(x in d['rules'] for x in d['contexts'])])

def activity(c,aid):
 a=c.execute('SELECT * FROM activities WHERE id=?',(aid,)).fetchone()
 if not a: return None
 out=dict(a); out['items']=[]
 for item in c.execute('SELECT * FROM activity_items WHERE activity_id=? ORDER BY position,id',(aid,)):
  r=c.execute('SELECT version_id FROM revisions WHERE id=?',(item['revision_id'],)).fetchone()
  out['items'].append(dict(item,card=revision_record(c,r[0],item['revision_id'])))
 return out

def citation(v):
 pos='、'.join('第 %02d 批第 %d 題'%(s['batch'],s['item']) for s in v['sources'])
 return '%s｜%s｜%s r%d｜%s%s'%(v.get('source_title',DECK),v['card_id'],v['id'],v['revision_no'],'靈感來源：' if v['source_card'] else '',pos)

def export_markdown(a):
 lines=['# '+a['title'],'','提問工作台｜依選入時的修訂匯出','']
 for i,x in enumerate(a['items'],1):
  v=x['card']; lines+=['## %d. %s'%(i,v['zh'] or '（待翻譯）'),'',v['en'],'','來源：'+citation(v)]
  for ref in v.get('research_sources',[]):
   lines+=['','參考來源：'+ref['title']+' · '+ref['kind'],ref['url']]
  if v.get('wording_status'):lines+=['',v['wording_status']+'；中英為本站編輯版本。']
  if v.get('followups'):
   lines+=['','### 需要時再追問','']
   for question in v['followups']:lines+=['- '+question['zh'],'  '+question['en']]
  if v['pilot']: lines+=['','> 本機試標，待人工核對。']
  if v['state']=='已封存' or v['archived']: lines+=['','> 此版本已封存；此處保留選用時的修訂。']
  if x['note']: lines+=['','帶領備註：'+x['note']]
  lines+=['']
 return '\n'.join(lines)

class APIError(Exception):
 def __init__(self,status,message): self.status=status; self.message=message

class Handler(BaseHTTPRequestHandler):
 server_version='QuestionCardStudio/0.1'
 def log_message(self,fmt,*args):
  # Avoid logging cookies, request bodies, or private query strings.
  print('%s %s'%(self.command,self.path.split('?')[0]),flush=True)
 def send(self,data,status=200,ctype='application/json; charset=utf-8',extra=None):
  body=(dump(data) if ctype.startswith('application/json') else data).encode() if not isinstance(data,bytes) else data
  self.send_response(status)
  for k,v in {'Content-Type':ctype,'Content-Length':str(len(body)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'same-origin','Content-Security-Policy':"default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",**(extra or {})}.items(): self.send_header(k,v)
  self.end_headers(); self.wfile.write(body)
 def session_token(self):
  cookie=SimpleCookie()
  try:cookie.load(self.headers.get('Cookie',''))
  except Exception:return ''
  return cookie['studio_session'].value if 'studio_session' in cookie else ''
 def current_session(self):return self.server.auth.session(self.session_token())
 def guard(self,write=False):
  if self.headers.get('Host') not in self.server.allowed_hosts:raise APIError(403,'網站來源不符合設定')
  self.login_session=self.current_session()
  if not self.login_session:raise APIError(401,'請先登入問問')
  if write:
   if self.headers.get('Origin') not in self.server.origins or self.headers.get('X-Studio-CSRF')!=self.login_session['csrf']:raise APIError(403,'請求驗證失敗，請重新載入')
 def body(self):
  size=int(self.headers.get('Content-Length','0'))
  if size<0:raise APIError(422,'內容長度不正確')
  if size>200000: raise APIError(413,'內容過大')
  try: return json.loads(self.rfile.read(size))
  except Exception: raise APIError(422,'JSON 格式錯誤')
 def do_GET(self): self.handle_request('GET')
 def do_POST(self): self.handle_request('POST')
 def do_PATCH(self): self.handle_request('PATCH')
 def do_DELETE(self): self.handle_request('DELETE')
 def handle_request(self,method):
  try:
   p=urlparse(self.path); path=unquote(p.path); qs=parse_qs(p.query)
   if self.headers.get('Host') not in self.server.allowed_hosts: raise APIError(403,'網站來源不符合設定')
   if path=='/api/v1/auth/status' and method=='GET':
    session=self.current_session()
    return self.send(dict(authenticated=bool(session),**({'csrf':session['csrf']} if session else {})))
   if path=='/api/v1/auth/login' and method=='POST':
    if self.headers.get('Origin') not in self.server.origins or self.headers.get_content_type()!='application/json':raise APIError(403,'請從問問登入頁操作')
    values=self.body()
    if not isinstance(values,dict):raise APIError(422,'登入格式不正確')
    token,status=self.server.auth.login(values)
    if status==429:return self.send({'message':'嘗試次數過多，請一分鐘後再試。'},429,extra={'Retry-After':'60'})
    if status!=200:raise APIError(401,'登入資料不正確，請檢查後再試。')
    self.server.auth.logout(self.session_token())
    return self.send({'authenticated':True},extra={'Set-Cookie':'studio_session=%s; HttpOnly; SameSite=Strict; Path=/; Max-Age=%d'%(token,TTL)})
   if path=='/api/v1/auth/logout' and method=='POST':
    self.guard(True);self.server.auth.logout(self.session_token())
    return self.send({'authenticated':False},extra={'Set-Cookie':'studio_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0'})
   if method=='GET' and path in ('/','/app.js','/style.css','/web/login.js','/web/login.css'):
    if path=='/app.js':self.guard()
    file=ROOT/'index.html' if path=='/' and not self.current_session() else ROOT/'web'/({'/':'app.html','/app.js':'app.js','/style.css':'style.css','/web/login.js':'login.js','/web/login.css':'login.css'}[path])
    ctype='text/html; charset=utf-8' if path=='/' else 'text/javascript; charset=utf-8' if path.endswith('.js') else 'text/css; charset=utf-8'
    return self.send(file.read_bytes(),ctype=ctype)
   self.guard(method!='GET')
   if path.startswith('/photos/') and method=='GET':
    file=(ROOT/'assets'/path.lstrip('/')).resolve()
    if file.parent!=(ROOT/'assets/photos').resolve() or not file.is_file(): raise APIError(404,'找不到照片')
    return self.send(file.read_bytes(),ctype='image/jpeg')
   if path=='/api/v1/bootstrap' and method=='GET':
    with connect() as c:
     stats={'sources':c.execute('SELECT COUNT(*) FROM sources').fetchone()[0],'cards':c.execute('SELECT COUNT(*) FROM cards').fetchone()[0],'active':c.execute("SELECT COUNT(DISTINCT card_id) FROM versions WHERE state='已啟用'").fetchone()[0],'drafts':c.execute("SELECT COUNT(*) FROM versions WHERE state='草稿'").fetchone()[0],'translated':sum(bool(json.loads(r[0]).get('zh','').strip()) for r in c.execute("SELECT content FROM revisions JOIN versions ON revisions.id=versions.latest_revision WHERE versions.kind='原題翻譯'"))}
     topics=sorted(set(t for r in c.execute('SELECT content FROM revisions JOIN versions ON revisions.id=versions.active_revision') for t in json.loads(r[0])['topics']))
    values=library_records()
    return self.send(dict(csrf=self.login_session['csrf'],stats=stats,ages=AGES,contexts=CONTEXTS,purposes=PURPOSES,sharing=SHARING,topics=topics,local=not bool(DATABASE_URL),ai=False,collections=[dict(x,count=len(search({'collection':x['id']},values))) for x in COLLECTIONS],recode_stages=RECODE_STAGES,ea_stages=EA_STAGES,bars_stages=BARS_STAGES,recode_guides=RECODE_GUIDES))
   if path=='/api/v1/cards' and method=='GET':
    f={k:qs.get(k,[]) for k in ['ages','contexts','topics']}; f.update({k:qs.get(k,[''])[0] for k in ['q','purpose','max_disclosure','sharing','age_match','collection','stage']})
    return self.send({'cards':search(f),'search_mode':'concept','query':f.get('q','')})
   if path.startswith('/api/v1/cards/') and method=='GET':
    cid=path.split('/')[-1]
    with connect() as c:
     ids=c.execute("SELECT id FROM versions WHERE card_id=? AND state='已啟用' ORDER BY id",(cid,)).fetchall()
     if not ids: raise APIError(404,'找不到卡片')
     return self.send({'versions':[revision_record(c,x[0]) for x in ids]})
   if re.fullmatch('/api/v1/cards/[^/]+/versions',path) and method=='POST':
    d=self.body(); cid=path.split('/')[4]; kind=d.get('kind')
    if kind not in ('同義改寫','延伸新題'): raise APIError(422,'問句關係不正確')
    with connect() as c:
     c.execute('BEGIN IMMEDIATE')
     original=c.execute('SELECT * FROM cards WHERE id=?',(cid,)).fetchone()
     if not original or original['archived']: raise APIError(404,'找不到可編輯原卡')
     if original['source_card']: raise APIError(422,'請從原始牌組題目建立改寫或延伸題')
     if kind=='延伸新題':
      count=c.execute("SELECT COUNT(*) FROM cards WHERE id LIKE 'EXT-%'").fetchone()[0]+1
      new_cid='EXT-%03d'%count
      c.execute('INSERT INTO cards(id,original_en,source_card) VALUES(?,?,?)',(new_cid,'',cid)); cid=new_cid
     no=c.execute('SELECT COUNT(*) FROM versions WHERE card_id=?',(cid,)).fetchone()[0]+1
     vid=cid+'-V%02d'%no
     c.execute('INSERT INTO versions(id,card_id,kind) VALUES(?,?,?)',(vid,cid,kind))
     rid=add_revision(c,vid,empty_content(original['original_en'] if kind=='同義改寫' else ''))
     c.commit()
     return self.send(revision_record(c,vid,rid),201)
   if path=='/api/v1/manage' and method=='GET':
    with connect() as c:
     records=[revision_record(c,r[0],r[1]) for r in c.execute('SELECT id,latest_revision FROM versions ORDER BY card_id,id')]
     query=qs.get('q',[''])[0]
     if query:
      records=[dict(v,relevance_score=concept_score(v,query)) for v in records]
      records=sorted([v for v in records if v['relevance_score']>0],key=lambda v:(-v['relevance_score'],v['id']))
     return self.send({'versions':records})
   if path=='/api/v1/imports/preview' and method=='POST':
    payload=preview_import()
    with connect() as c: c.execute('INSERT OR REPLACE INTO imports(id,preview) VALUES(?,?)',(payload['digest'],dump(payload)))
    return self.send(payload)
   if re.fullmatch('/api/v1/imports/[a-f0-9]+/commit',path) and method=='POST':
    iid=path.split('/')[-2]
    with connect() as c: row=c.execute('SELECT preview FROM imports WHERE id=?',(iid,)).fetchone()
    if not row: raise APIError(404,'請先預覽匯入')
    return self.send(commit_import(json.loads(row[0])))
   if path=='/api/v1/duplicates' and method=='GET':
    payload=preview_import(); candidates=[]
    with connect() as c:
     for d in payload['duplicates']:
      occ=[dict(c.execute('SELECT * FROM sources WHERE batch=? AND item=?',(x['batch'],x['item'])).fetchone()) for x in d['occurrences']]
      candidates.append(dict(d,sources=occ,merged=len({x['card_id'] for x in occ})==1))
    return self.send({'candidates':candidates})
   if path=='/api/v1/duplicates/merge' and method=='POST':
    d=self.body(); keep=d['keep']; other=d['other']
    if keep==other: raise APIError(422,'請選擇不同卡片')
    with connect() as c:
     c.execute('BEGIN IMMEDIATE')
     cards=[c.execute('SELECT * FROM cards WHERE id=?',(x,)).fetchone() for x in (keep,other)]
     if not all(cards) or not cards[0]['original_en'] or norm(cards[0]['original_en'])!=norm(cards[1]['original_en']): raise APIError(422,'只允許合併完全同文的來源')
     c.execute('UPDATE sources SET card_id=? WHERE card_id=?',(keep,other))
     c.execute('UPDATE cards SET archived=1 WHERE id=?',(other,))
     c.execute("UPDATE versions SET state='已封存' WHERE card_id=?",(other,))
     c.execute('INSERT INTO audit(action,target) VALUES(?,?)',('merge',keep+' '+other))
    return self.send({'ok':True})
   if re.fullmatch('/api/v1/versions/[^/]+(?:/(?:publish|archive|restore))?',path) and method in ('PATCH','POST'):
    d=self.body(); parts=path.split('/'); vid=parts[4]; action=parts[5] if len(parts)>5 else 'edit'
    with connect() as c:
     c.execute('BEGIN IMMEDIATE'); v=c.execute('SELECT * FROM versions WHERE id=?',(vid,)).fetchone()
     if not v: raise APIError(404,'找不到版本')
     if d.get('expected_revision')!=v['latest_revision']: raise APIError(409,'此版本已被其他頁面更新。請重新載入後再編輯。')
     if action=='edit':
      content=dict(json.loads(c.execute('SELECT content FROM revisions WHERE id=?',(v['latest_revision'],)).fetchone()[0]),**d['content']); validate_content(content,v['kind'])
      if v['kind'] not in ('延伸新題','重新編寫','新編應用題'): content['en']=c.execute('SELECT original_en FROM cards WHERE id=?',(v['card_id'],)).fetchone()[0]
      rid=add_revision(c,vid,content)
     elif action=='restore':
      row=c.execute('SELECT content FROM revisions WHERE id=? AND version_id=?',(d.get('revision_id'),vid)).fetchone()
      if not row: raise APIError(404,'找不到歷史修訂')
      rid=add_revision(c,vid,json.loads(row[0]))
     elif action=='publish':
      record=revision_record(c,vid,v['latest_revision'])
      if record['archived']: raise APIError(422,'此卡已併入其他卡片，無法重新啟用')
      if not complete(record): raise APIError(422,'啟用前請填寫中英問句、年齡、情境、目的及各情境分享條件')
      c.execute("UPDATE versions SET state='已啟用',active_revision=latest_revision WHERE id=?",(vid,)); rid=v['latest_revision']
     else:
      c.execute("UPDATE versions SET state='已封存' WHERE id=?",(vid,)); rid=v['latest_revision']
     c.execute('INSERT INTO audit(action,target) VALUES(?,?)',(action,vid))
     c.commit()
     return self.send(revision_record(c,vid,rid))
   if re.fullmatch('/api/v1/versions/[^/]+/history',path) and method=='GET':
    with connect() as c: return self.send({'history':[dict(x,content=json.loads(x['content'])) for x in c.execute('SELECT * FROM revisions WHERE version_id=? ORDER BY number DESC',(path.split('/')[4],))]})
   if path=='/api/v1/activities':
    with connect() as c:
     if method=='GET': return self.send({'activities':[activity(c,r[0]) for r in c.execute('SELECT id FROM activities ORDER BY id DESC')]})
     if method=='POST':
      d=self.body(); title=str(d.get('title','未命名活動')).strip()[:200] or '未命名活動'
      aid=c.execute('INSERT INTO activities(title) VALUES(?)',(title,)).lastrowid
      c.commit()
      return self.send(activity(c,aid),201)
   if re.fullmatch('/api/v1/activities/[0-9]+(?:/export)?',path):
    aid=int(path.split('/')[4])
    with connect() as c:
     a=activity(c,aid)
     if not a: raise APIError(404,'找不到活動')
     if path.endswith('/export') and method=='GET': return self.send(export_markdown(a),ctype='text/markdown; charset=utf-8',extra={'Content-Disposition':'attachment; filename="activity-%s.md"'%aid})
     if method=='PATCH':
      d=self.body(); c.execute('BEGIN IMMEDIATE')
      if 'title' in d: c.execute('UPDATE activities SET title=? WHERE id=?',(str(d['title'])[:200] or '未命名活動',aid))
      if 'add_revision' in d:
       rid=d['add_revision']; row=c.execute('SELECT version_id FROM revisions WHERE id=?',(rid,)).fetchone()
       if not row: raise APIError(422,'修訂不存在')
       v=revision_record(c,row[0],rid)
       if v['state']!='已啟用' or v['archived'] or rid!=v['active_revision']: raise APIError(409,'題卡已更新或封存，請重新選取')
       c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,?)',(aid,rid,len(a['items'])))
      if 'items' in d:
       existing={x['id'] for x in a['items']}; items=d['items']; ids=[x['id'] for x in items]
       if len(set(ids))!=len(ids) or not set(ids).issubset(existing): raise APIError(422,'清單項目不正確')
       for x in existing-set(ids): c.execute('DELETE FROM activity_items WHERE id=? AND activity_id=?',(x,aid))
       for i,x in enumerate(items): c.execute('UPDATE activity_items SET position=?,note=? WHERE id=? AND activity_id=?',(i,str(x.get('note',''))[:5000],x['id'],aid))
      c.execute('UPDATE activities SET updated_at=CURRENT_TIMESTAMP WHERE id=?',(aid,))
      c.commit()
      return self.send(activity(c,aid))
   if path.startswith('/api/v1/ai') or path.startswith('/api/v1/coach'): raise APIError(503,'本機版尚未啟用 AI，請使用題庫搜尋')
   raise APIError(404,'找不到此頁面')
  except APIError as e: self.send({'message':e.message,'code':str(e.status),'request_id':secrets.token_hex(6)},e.status)
  except (ValueError,KeyError,TypeError) as e: self.send({'message':str(e),'code':'INVALID_INPUT'},422)
  except Exception:
   import traceback; traceback.print_exc(); self.send({'message':'服務發生錯誤，請稍後重試','code':'INTERNAL_ERROR'},500)

def main():
 global DB_PATH
 parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765); parser.add_argument('--db',type=Path,default=DB_PATH); parser.add_argument('--spoken',action='store_true',help='Apply short spoken questions and optional follow-ups'); parser.add_argument('--themes',action='store_true',help='Apply five editorial theme collections and rewritten versions'); parser.add_argument('--translate-all',action='store_true',help='Fill all missing source translations and enable untouched adult/private local drafts'); parser.add_argument('--demo',action='store_true',help='Explicitly enable local-only pilot translations'); args=parser.parse_args()
 if os.environ.get('APP_ENV','local')!='local': raise SystemExit('This local server refuses non-local environments. Google OAuth is not configured.')
 DB_PATH=args.db; initialize(); payload=preview_import(); result=commit_import(payload)
 if args.demo: pilot_seed()
 if args.translate_all: print('Completed %d missing translations.'%complete_translations(),flush=True)
 if args.themes:
  from theme_migration import apply
  with connect() as c:
   c.execute('BEGIN IMMEDIATE'); print('Themes: '+dump(apply(c,add_revision,revision_record)),flush=True)
 if args.spoken:
  from spoken_migration import apply as apply_spoken
  with connect() as c:
   c.execute('BEGIN IMMEDIATE'); print('Language QA: '+dump(apply_spoken(c,add_revision,revision_record)),flush=True)
 if args.themes:
  from parent_self_content import apply as apply_parent_self
  with connect() as c:
   c.execute('BEGIN IMMEDIATE'); print('Parent self questions: '+dump(apply_parent_self(c,add_revision,revision_record)),flush=True)
 if args.themes:
  from bars_content import apply as apply_bars
  with connect() as c:
   c.execute('BEGIN IMMEDIATE'); print('Bars inquiry: '+dump(apply_bars(c,add_revision,revision_record)),flush=True)
 try:auth=Auth.load()
 except Exception:raise SystemExit('請先執行 python3 -B local_auth.py 建立本機登入設定。')
 server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
 server.auth=auth
 server.allowed_hosts={'127.0.0.1:%d'%args.port,'localhost:%d'%args.port}; server.origins={'http://'+x for x in server.allowed_hosts}
 print('Question Card Studio · Local: http://127.0.0.1:%d'%args.port,flush=True)
 print('Imported %d new sources. Pilot annotations: %s'%(result['inserted'],args.demo),flush=True)
 try: server.serve_forever()
 except KeyboardInterrupt: pass
 finally: server.server_close()
if __name__=='__main__': main()
