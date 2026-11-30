import importlib.util,os,pathlib,plistlib,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name):
 s=importlib.util.spec_from_file_location(name,ROOT/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
class SetupTests(unittest.TestCase):
 def test_vault_init_preserves_existing_notes(self):
  with tempfile.TemporaryDirectory() as t:
   m=load('init_vault');v=m.initialize(t);p=v/'memory/PROFILE.md';p.write_text('# My confirmed goal\nKeep this')
   m.initialize(t);self.assertIn('Keep this',p.read_text());self.assertTrue((v/'wiki/projects').is_dir())
 def test_background_recipe_isolated(self):
  with tempfile.TemporaryDirectory(prefix='setup with spaces ') as t:
   root=pathlib.Path(t);base=root/'support';out=root/'generated';paths=load('prepare_macos_dashboard').prepare(base,out,9876)
   self.assertEqual(len(paths),2);server,refresh=[plistlib.loads(p.read_bytes()) for p in paths]
   self.assertIn('9876',server['ProgramArguments']);self.assertTrue(server['KeepAlive']);self.assertEqual(refresh['StartInterval'],3600)
   self.assertEqual(server['EnvironmentVariables']['SECOND_BRAIN_USAGE_HOME'],str(base.resolve()))
   self.assertTrue((base/'runtime/usage-dashboard/app.js').is_file());self.assertEqual(base.stat().st_mode&0o777,0o700)
   with self.assertRaises(ValueError):load('prepare_macos_dashboard').prepare(base,out,80)
if __name__=='__main__':unittest.main()
