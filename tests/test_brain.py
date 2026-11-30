import concurrent.futures, importlib.util, json, pathlib, subprocess, tempfile, unittest
MODULE=pathlib.Path(__file__).resolve().parents[1]/'bin/brain.py'
spec=importlib.util.spec_from_file_location('brain',MODULE);b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)

class BrainTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();b.ROOT=pathlib.Path(self.tmp.name).resolve();b.VAULT=b.ROOT/'vault';b.STATE=b.ROOT/'.state';b.VAULT.mkdir();b.STATE.mkdir()
  (b.VAULT/'memory').mkdir();(b.VAULT/'memory/PROFILE.md').write_text('# Profile\nTest');(b.VAULT/'SCHEMA.md').write_text('# Schema\nTest')
 def tearDown(self): self.tmp.cleanup()
 def source(self): return b.capture('Evidence','Verified project deadline in November','user statement')['path']
 def test_search_and_read(self):
  p=self.source();hits=b.search('November');self.assertIn(p,[h['path'] for h in hits]);self.assertTrue(b.read(p)['revision'])
  self.assertEqual(b.search('" ) OR ***'),[])
 def test_source_immutable_and_path_escape(self):
  p=self.source()
  for path in [p,'../outside.md','/tmp/outside.md','wiki/../../outside.md']:
   with self.assertRaises(ValueError):b.publish(path,'# Unsafe',[p])
  with self.assertRaises(ValueError):b.read('../outside.md')
  outside=b.ROOT/'outside.md';outside.write_text('secret');(b.VAULT/'escape.md').symlink_to(outside)
  with self.assertRaises(ValueError):b.read('escape.md')
 def test_revision_conflict_and_history(self):
  p=self.source();note=b.publish('wiki/projects/test.md','# Project\nFirst',[p]);rev=note['revision']
  b.publish('wiki/projects/test.md','# Project\nSecond',[p],rev)
  with self.assertRaises(ValueError):b.publish('wiki/projects/test.md','# Project\nStale',[p],rev)
  self.assertEqual(len([p for p in (b.STATE/'history').rglob('*.md') if p.is_file()]),1)
 def test_concurrent_capture(self):
  with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
   paths=list(pool.map(lambda i:b.capture('Same name','Note '+str(i))['path'], range(18)))
  self.assertEqual(len(set(paths)),18)
  self.assertEqual(len(list((b.VAULT/'raw').glob('*.md'))),18)
 def test_concurrent_publish(self):
  p=self.source();rev=b.publish('wiki/projects/test.md','# Project\nFirst',[p])['revision']
  def update(i):
   try:b.publish('wiki/projects/test.md','# Project\n'+str(i),[p],rev);return True
   except ValueError:return False
  with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(update,range(3)))
  self.assertEqual(sum(results),1)
 def test_review_detects_unsynthesized_source(self):
  p=self.source();self.assertTrue(any(i['path']==p for i in b.review()['issues']))
  b.publish('wiki/topics/test.md','# Synthesis',[p]);self.assertFalse(any(i['path']==p for i in b.review()['issues']))
 def test_correction_review(self):
  p=b.correction('Use brief summaries','Explicit user request')['path'];self.assertIn(p,b.review()['corrections_to_review'])
  target=b.approve(p)['path'];self.assertIn('Status: confirmed',b.read(target)['content']);self.assertEqual(len(b.context('preference')['confirmed_preferences']),1);self.assertNotIn(p,b.review()['corrections_to_review'])
 def test_import_dedup_change_and_exclusion(self):
  source_tmp=tempfile.TemporaryDirectory();self.addCleanup(source_tmp.cleanup);folder=pathlib.Path(source_tmp.name).resolve();(folder/'a.md').write_text('# A\nOne')
  (folder/'.env').write_text('password=hidden');(folder/'key.txt').write_text('-----BEGIN RSA PRIVATE KEY-----')
  self.assertEqual(len(b.import_folder(str(folder))['imported']),1)
  self.assertEqual(len(b.import_folder(str(folder))['imported']),0)
  (folder/'a.md').write_text('# A\nTwo');self.assertEqual(len(b.import_folder(str(folder))['imported']),1)
 def test_backup_restore(self):
  self.source();backup=pathlib.Path(b.backup()['backup']);self.assertTrue(backup.exists())
  import zipfile
  with zipfile.ZipFile(backup) as z:self.assertTrue(any(n.startswith('vault/raw/') for n in z.namelist()))
 def test_mcp_protocol(self):
  messages=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-11-25'}},{'jsonrpc':'2.0','method':'notifications/initialized'},{'jsonrpc':'2.0','id':2,'method':'tools/list'},{'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'brain_search','arguments':{'query':42}}},{'jsonrpc':'2.0','id':4,'method':'ping'}]
  run=subprocess.run(['/usr/bin/python3',str(MODULE),'mcp'],input='\n'.join(json.dumps(m) for m in messages)+'\n',text=True,capture_output=True,check=True)
  responses=[json.loads(s) for s in run.stdout.splitlines()];self.assertEqual(len(responses),4)
  self.assertIn('tools',responses[0]['result']['capabilities']);self.assertEqual(len(responses[1]['result']['tools']),9);self.assertTrue(responses[2]['result']['isError']);self.assertEqual(responses[-1]['id'],4)

if __name__=='__main__':unittest.main(verbosity=2)
