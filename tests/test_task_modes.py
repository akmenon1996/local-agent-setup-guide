import urllib.request
import contextlib,importlib.util,io,json,pathlib,runpy,sys,tempfile,types,unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TaskModeTests(unittest.TestCase):
 def call(self,mode):
  captured={};events=[]
  class Reply:
   def __enter__(self):return io.BytesIO(json.dumps({'choices':[{'text':'Test proposal','finish_reason':'stop'}],'usage':{'prompt_tokens':12,'completion_tokens':3,'total_tokens':15}}).encode())
   def __exit__(self,*args):pass
  def open_request(req,**kwargs):captured.update(json.loads(req.data));return Reply()
  usage=types.SimpleNamespace(record_local=lambda **kw:events.append(kw))
  spec=importlib.util.spec_from_file_location('task_modes',ROOT/'bin/task_modes.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
  args=['local_coder.py','Synthetic task','--label','Synthetic']+(['--mode',mode] if mode else [])
  with patch.dict(sys.modules,{'usage':usage,'task_modes':m}),patch.object(sys,'argv',args),patch('urllib.request.urlopen',open_request),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):runpy.run_path(str(ROOT/'bin/local_coder.py'),run_name='__main__')
  return captured,events
 def test_default_retains_code_contract(self):
  payload,events=self.call(None);self.assertIn('unified diff',payload['prompt']);self.assertEqual(events[-1]['label'],'Synthetic');self.assertEqual(events[-1]['total'],15)
 def test_writing_does_not_request_patch_and_is_tracked(self):
  payload,events=self.call('writing');self.assertIn('Do not invent facts',payload['prompt']);self.assertNotIn('return a unified diff',payload['prompt']);self.assertEqual(events[-1]['label'],'[writing] Synthetic');self.assertEqual(events[-1]['status'],'completed')
 def test_reasoning_retains_independent_verification(self):
  payload,events=self.call('reasoning');self.assertIn('independently verify',payload['prompt']);self.assertEqual(events[-1]['label'],'[reasoning] Synthetic')
if __name__=='__main__':unittest.main()
