import json,os,pathlib,socket,subprocess,sys,tempfile,time,unittest,urllib.request,urllib.error
ROOT=pathlib.Path(__file__).resolve().parents[1]
class HTTPTests(unittest.TestCase):
 def test_local_assets_api_and_boundaries(self):
  with tempfile.TemporaryDirectory() as t:
   with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
   env=dict(os.environ,SECOND_BRAIN_USAGE_HOME=t,CODEX_HOME=t+'/empty-codex')
   p=subprocess.Popen([sys.executable,str(ROOT/'bin/usage.py'),'serve','--port',str(port)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
   try:
    base=f'http://127.0.0.1:{port}'
    for _ in range(60):
     try:
      with urllib.request.urlopen(base+'/health',timeout=1) as response:self.assertTrue(json.load(response)['ok'])
      break
     except urllib.error.URLError:
      if p.poll() is not None:self.fail(p.stderr.read().decode())
      time.sleep(0.05)
    else:self.fail('Server did not become ready')
    for route in ['/','/app.js','/aggregate.js','/style.css']:
     with urllib.request.urlopen(base+route) as response:self.assertEqual(response.status,200);self.assertTrue(response.read())
    with urllib.request.urlopen(base+'/api/usage') as response:d=json.load(response);self.assertEqual(d['cloud'],[]);self.assertEqual(d['local'],[])
    for route,headers,code in [('/health',{'Host':'other.example'},403),('/api/usage',{'Origin':'https://other.example'},403),('/../bin/brain.py',{},404)]:
     with self.assertRaises(urllib.error.HTTPError) as error:urllib.request.urlopen(urllib.request.Request(base+route,headers=headers))
     self.assertEqual(error.exception.code,code)
   finally:p.terminate();p.communicate(timeout=5)
if __name__=='__main__':unittest.main()
