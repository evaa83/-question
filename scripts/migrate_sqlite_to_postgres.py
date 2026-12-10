#!/usr/bin/env python3
"""Copy a consistent SQLite snapshot into an EMPTY PostgreSQL database; never overwrite."""
import argparse,os,sqlite3,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import studio

TABLES=('cards','versions','revisions','sources','imports','activities','activity_items','audit','content_updates')
def migrate(source,database_url):
 if not database_url:raise ValueError('DATABASE_URL is required')
 previous=studio.DATABASE_URL;studio.DATABASE_URL=database_url
 snapshot=sqlite3.connect(':memory:');snapshot.row_factory=sqlite3.Row
 try:
  with sqlite3.connect(Path(source).resolve().as_uri()+'?mode=ro',uri=True) as original:original.backup(snapshot)
  studio.initialize()
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   # Refuse to replace any existing application data, even if only one table has rows.
   for table in TABLES:
    if table=='content_updates':c.execute('CREATE TABLE IF NOT EXISTS content_updates(key TEXT PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)')
    if c.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]:raise ValueError('Target database must be empty; no data was overwritten')
   present={r[0] for r in snapshot.execute("SELECT name FROM sqlite_master WHERE type='table'")};counts={}
   for table in TABLES:
    if table not in present:continue
    order=' ORDER BY CASE WHEN source_card IS NULL THEN 0 ELSE 1 END,id' if table=='cards' else ''
    rows=snapshot.execute('SELECT * FROM '+table+order).fetchall();counts[table]=len(rows)
    if not rows:continue
    columns=rows[0].keys();sql='INSERT INTO '+table+'('+','.join(columns)+') VALUES('+','.join('?' for _ in columns)+')'
    # Psycopg batches the copy in pipeline mode, avoiding a network round trip per row.
    from database import sql_for_postgres
    with c.raw.cursor() as cursor:
     cursor.executemany(sql_for_postgres(sql,()),[tuple(row) for row in rows])
   for table in ('revisions','activities','activity_items','audit'):
    next_id=c.execute('SELECT COALESCE(MAX(id),0)+1 FROM '+table).fetchone()[0]
    c.execute("SELECT setval(pg_get_serial_sequence(?, 'id'), ?, false)",(table,next_id))
   return counts
 finally:snapshot.close();studio.DATABASE_URL=previous

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,required=True);args=parser.parse_args()
 try:result=migrate(args.source,os.environ.get('DATABASE_URL'))
 except Exception:raise SystemExit('Migration failed. Target must be empty and source must be readable; credential details are withheld.')
 print('Migration completed. Row counts: '+str(result))
