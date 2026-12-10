"""SQLite for local use; PostgreSQL for Cloud Run. Keep existing revision IDs and SQL semantics."""
import re

AUTO_TABLES={'revisions','activities','activity_items','audit'}
WRITE_LOCK=719031
class Row(dict):
 def __getitem__(self,key):return tuple(self.values())[key] if isinstance(key,int) else super().__getitem__(key)

class Cursor:
 def __init__(self,cursor=None,lastrowid=None):self.cursor=cursor;self.lastrowid=lastrowid
 def fetchone(self):
  row=self.cursor.fetchone() if self.cursor else None
  return Row(row) if row is not None else None
 def fetchall(self):return [Row(r) for r in self.cursor.fetchall()] if self.cursor else []
 def __iter__(self):return iter(self.fetchall())
 @property
 def rowcount(self):return self.cursor.rowcount if self.cursor else 0

def sql_for_postgres(sql,parameters):
 # Translate only placeholders outside quoted SQL literals; values remain driver parameters.
 out=[];quoted=False;i=0
 while i<len(sql):
  char=sql[i]
  if char=="'":
   out.append(char)
   if quoted and i+1<len(sql) and sql[i+1]=="'":out.append("'");i+=2;continue
   quoted=not quoted
  elif char=='?' and not quoted:out.append('%s')
  elif char=='%' and parameters is not None:out.append('%%')
  else:out.append(char)
  i+=1
 text=''.join(out)
 text=re.sub(r'\bid INTEGER PRIMARY KEY\b','id BIGSERIAL PRIMARY KEY',text,flags=re.I)
 text=re.sub(r'\bDEFAULT CURRENT_TIMESTAMP\b','DEFAULT (CURRENT_TIMESTAMP::text)',text,flags=re.I)
 if re.match(r'\s*INSERT OR REPLACE INTO imports\b',text,re.I):
  text=re.sub(r'INSERT OR REPLACE','INSERT',text,count=1,flags=re.I).rstrip(';')+' ON CONFLICT (id) DO UPDATE SET preview=EXCLUDED.preview, committed=0'
 return text

class Postgres:
 def __init__(self,url):
  import psycopg
  from psycopg.rows import dict_row
  self.raw=psycopg.connect(url,connect_timeout=15,row_factory=dict_row)
 def execute(self,sql,parameters=None):
  if sql.strip().upper().startswith('PRAGMA '):return Cursor()
  if sql.strip().upper()=='BEGIN IMMEDIATE':return Cursor(self.raw.execute('SELECT pg_advisory_xact_lock(%s)',(WRITE_LOCK,)))
  text=sql_for_postgres(sql,parameters)
  table=re.match(r'\s*INSERT INTO\s+(\w+)\b',text,re.I)
  generated=bool(table and table[1] in AUTO_TABLES and 'RETURNING' not in text.upper())
  if generated:text=text.rstrip(';')+' RETURNING id'
  cursor=self.raw.execute(text,parameters)
  return Cursor(cursor,lastrowid=cursor.fetchone()['id']) if generated else Cursor(cursor)
 def executescript(self,script):
  for statement in script.split(';'):
   if statement.strip():self.execute(statement)
 def commit(self):self.raw.commit()
 def rollback(self):self.raw.rollback()
 def close(self):self.raw.close()
 def __enter__(self):return self
 def __exit__(self,kind,value,tb):
  try:self.raw.rollback() if kind else self.raw.commit()
  finally:self.raw.close()
