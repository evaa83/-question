"""Opt-in real PostgreSQL integration. Uses only a disposable local server and fake credentials."""
import importlib.util,os,tempfile,unittest
from pathlib import Path
import studio
from local_auth import make_config
from persistent_auth import DatabaseAuth
from theme_migration import apply as themes
from spoken_migration import apply as spoken
from parent_self_content import apply as parents
from bars_content import apply as bars

@unittest.skipUnless(os.environ.get('WENWEN_TEST_POSTGRES')=='1','Set WENWEN_TEST_POSTGRES=1 with test-only pgserver installed')
class PostgresTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  import pgserver
  cls.tmp=tempfile.TemporaryDirectory(prefix='wenwen-pg-');cls.pg=pgserver.get_server(Path(cls.tmp.name)/'database',cleanup_mode='stop');cls.previous=studio.DATABASE_URL;studio.DATABASE_URL=cls.pg.get_uri()
  studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed();studio.complete_translations()
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   for migration in (themes,spoken,parents,bars):migration(c,studio.add_revision,studio.revision_record)
 @classmethod
 def tearDownClass(cls):studio.DATABASE_URL=cls.previous;cls.pg.cleanup();cls.tmp.cleanup()
 def test_cloud_run_factory_requires_database_and_uses_shared_sessions(self):
  from production import create_app
  import json
  with self.assertRaises(ValueError):create_app({'K_SERVICE':'wenwen'})
  previous_path=studio.DB_PATH
  try:
   with tempfile.TemporaryDirectory() as tmp:
    file=Path(tmp)/'auth.json';file.write_text(json.dumps(make_config({'username':'factory-user','password':'factory-password','code':'factory-code'})))
    app=create_app({'K_SERVICE':'wenwen','DATABASE_URL':studio.DATABASE_URL,'PUBLIC_ORIGIN':'https://questions.example','STUDIO_AUTH_FILE':str(file)})
    self.assertTrue(callable(app))
  finally:studio.DB_PATH=previous_path
 def test_sqlite_snapshot_migration_preserves_ids_and_rejects_overwrite(self):
  import pgserver
  from scripts.migrate_sqlite_to_postgres import migrate
  previous_url=studio.DATABASE_URL;previous_path=studio.DB_PATH
  with tempfile.TemporaryDirectory() as tmp:
   pg=pgserver.get_server(Path(tmp)/'pg',cleanup_mode='stop')
   try:
    studio.DATABASE_URL=None;studio.DB_PATH=Path(tmp)/'source.sqlite3';studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed()
    with studio.connect() as c:
     v=studio.revision_record(c,'QTS-003-V01');aid=c.execute('INSERT INTO activities(title) VALUES(?)',('Snapshot activity',)).lastrowid
     c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,0)',(aid,v['revision_id']))
    counts=migrate(studio.DB_PATH,pg.get_uri());self.assertEqual(counts['sources'],200)
    studio.DATABASE_URL=pg.get_uri()
    with studio.connect() as c:
     saved=studio.activity(c,aid);self.assertEqual(saved['items'][0]['card']['revision_id'],v['revision_id'])
     new_id=c.execute('INSERT INTO activities(title) VALUES(?)',('Next activity',)).lastrowid;self.assertGreater(new_id,aid)
    with self.assertRaises(ValueError):migrate(studio.DB_PATH,pg.get_uri())
   finally:
    studio.DATABASE_URL=previous_url;studio.DB_PATH=previous_path;pg.cleanup()
 def test_full_library_and_revision_snapshot(self):
  with studio.connect() as c:
   for record in studio.library_records():
    self.assertEqual(record,studio.revision_record(c,record['id']))
  self.assertEqual(len(studio.search({'collection':'bars'})),36);self.assertEqual(len(studio.search({'collection':'parents'})),80)
  with studio.connect() as c:
   v=studio.revision_record(c,'BARS-001-V01');aid=c.execute('INSERT INTO activities(title) VALUES(?)',('PG activity',)).lastrowid
   c.execute('INSERT INTO activity_items(activity_id,revision_id,position) VALUES(?,?,?)',(aid,v['revision_id'],0))
   snapshot=studio.activity(c,aid);self.assertEqual(snapshot['items'][0]['card']['zh'],v['zh']);self.assertIn(v['zh'],studio.export_markdown(snapshot))
  with studio.connect() as c:self.assertEqual(studio.activity(c,aid)['title'],'PG activity')
 def test_preview_upsert_and_transactions(self):
  with studio.connect() as c:
   c.execute('INSERT OR REPLACE INTO imports(id,preview) VALUES(?,?)',('fixture','one'))
   c.execute('INSERT OR REPLACE INTO imports(id,preview) VALUES(?,?)',('fixture','two'))
   self.assertEqual(c.execute('SELECT preview FROM imports WHERE id=?',('fixture',)).fetchone()[0],'two')
  with self.assertRaises(RuntimeError):
   with studio.connect() as c:
    c.execute('INSERT INTO activities(title) VALUES(?)',('rolled back',));raise RuntimeError('rollback')
  with studio.connect() as c:self.assertFalse(c.execute('SELECT 1 FROM activities WHERE title=?',('rolled back',)).fetchone())
 def test_credential_rotation_invalidates_existing_session(self):
  values={'username':'rotate-fixture','password':'rotate-password','code':'rotate-code'}
  first=DatabaseAuth(make_config(values),studio.connect);token,status=first.login(values);self.assertEqual(status,200)
  changed=dict(values,code='new-rotate-code');second=DatabaseAuth(make_config(changed),studio.connect)
  self.assertIsNone(second.session(token));self.assertIsNotNone(first.session(token));first.logout(token)
 def test_shared_sessions_logout_and_limit(self):
  values={'username':'pg-fixture-user','password':'pg-fixture-password','code':'pg-fixture-code'};config=make_config(values);a=DatabaseAuth(config,studio.connect);b=DatabaseAuth(config,studio.connect)
  token,status=a.login(values);self.assertEqual(status,200);self.assertEqual(a.session(token),b.session(token))
  b.logout(token);self.assertIsNone(a.session(token))
  for i in range(5):self.assertEqual((a if i%2 else b).login({})[1],401)
  self.assertEqual(b.login(values)[1],429)
 def test_repeat_initialization_preserves_versions(self):
  with studio.connect() as c:before=c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0]
  studio.initialize();studio.commit_import(studio.preview_import());studio.pilot_seed();studio.complete_translations()
  with studio.connect() as c:
   c.execute('BEGIN IMMEDIATE')
   for migration in (themes,spoken,parents,bars):migration(c,studio.add_revision,studio.revision_record)
   self.assertEqual(c.execute('SELECT COUNT(*) FROM revisions').fetchone()[0],before)
