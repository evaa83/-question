import tempfile,unittest
from pathlib import Path
from scripts.build_pages import build,ROOT,PUBLIC_FILES

class PublicEntryTests(unittest.TestCase):
 def test_export_only_login_and_public_resources(self):
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp);build(out)
   files={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file()}
   self.assertEqual(files,set(PUBLIC_FILES)|{'.nojekyll'})
   html=(out/'index.html').read_text();self.assertIn('登入問問',html);self.assertNotIn('id="main"',html)
   for name in ['web/login.css','web/login.js']:self.assertIn('./'+name,html);self.assertTrue((out/name).exists())
   self.assertIn('method="post"',html);self.assertIn('required disabled',html)
   self.assertNotIn('/login.css"',html.replace('./web/login.css"',''))
   js=(out/'web/login.js').read_text();self.assertIn("new URL('../',document.currentScript.src)",js)
   self.assertIn('if(!available)return',js)
 def test_refuse_to_publish_unexpected_files(self):
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp);(out/'auth.json').write_text('private-placeholder')
   with self.assertRaises(ValueError):build(out)
 def test_no_duplicate_login_html_or_old_app_name(self):
  self.assertFalse((ROOT/'web/login.html').exists());self.assertFalse((ROOT/'web/index.html').exists())
  self.assertTrue((ROOT/'web/app.html').exists())
