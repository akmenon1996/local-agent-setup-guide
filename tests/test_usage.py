import importlib.util,json,os,pathlib,tempfile,unittest
MODULE=pathlib.Path(__file__).resolve().parents[1]/'bin/usage.py';spec=importlib.util.spec_from_file_location('usage',MODULE);u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)
class UsageTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name).resolve();u.ROOT=self.root;u.STATE=self.root/'.state';u.DB=u.STATE/'test.sqlite';(self.root/'usage-dashboard').mkdir();self.home=self.root/'codex';(self.home/'sessions').mkdir(parents=True);self.old=os.environ.get('CODEX_HOME');os.environ['CODEX_HOME']=str(self.home)
 def tearDown(self):
  if self.old is None:os.environ.pop('CODEX_HOME',None)
  else:os.environ['CODEX_HOME']=self.old
  self.tmp.cleanup()
 def event(self,kind,payload):return json.dumps({'timestamp':'2026-11-30T01:00:00Z','type':kind,'payload':payload})+'\n'
 def base(self,model='guide',source='vscode'):
  return self.event('session_meta',{'id':'s1','session_id':'thread1','cwd':'/work/project','source':source})+self.event('turn_context',{'model':model,'turn_id':'t1'})
 def usage(self,response='r1',n=100):return self.event('token_usage_record',{'response_id':response,'usage':{'input_tokens':n,'cached_input_tokens':n-20,'output_tokens':10,'reasoning_output_tokens':3,'total_tokens':n+10}})
 def test_response_dedup_and_repeat_refresh(self):
  p=self.home/'sessions/a.jsonl';p.write_text(self.base()+self.usage()+self.usage()+self.event('event_msg',{'type':'token_count','info':{'total_token_usage':{'input_tokens':100,'total_tokens':110}}}))
  u.refresh();u.refresh();r=u.dashboard_data()['cloud'];self.assertEqual(len(r),1);self.assertEqual(r[0]['input'],100);self.assertEqual(r[0]['cached'],80);self.assertEqual(r[0]['output'],10)
 def test_new_record_and_model_switch(self):
  p=self.home/'sessions/a.jsonl';p.write_text(self.base()+self.usage());u.refresh()
  with p.open('a') as f:f.write(self.event('turn_context',{'model':'second-model'})+self.usage('r2',200))
  u.refresh();r=u.dashboard_data()['cloud'];self.assertEqual(len(r),2);self.assertEqual(r[-1]['model'],'second-model')
 def test_system_separate(self):
  (self.home/'sessions/a.jsonl').write_text(self.base('codex-auto-review',{'subagent':{'other':'guardian'}})+self.usage());u.refresh();self.assertEqual(u.dashboard_data()['cloud'][0]['kind'],'system')
 def test_cumulative_deltas_no_doublecount(self):
  def count(total,last):return self.event('event_msg',{'type':'token_count','info':{'total_token_usage':{'input_tokens':total,'total_tokens':total},'last_token_usage':{'input_tokens':last,'total_tokens':last}}})
  (self.home/'sessions/a.jsonl').write_text(self.base()+count(500,100)+count(500,100)+count(550,50));u.refresh();r=u.dashboard_data()['cloud'];self.assertEqual(sum(x['total'] for x in r),150)
 def test_partial_line_recovered(self):
  p=self.home/'sessions/a.jsonl';last=self.usage();p.write_text(self.base()+last[:40]);u.refresh();self.assertEqual(len(u.dashboard_data()['cloud']),0)
  p.write_text(self.base()+last);u.refresh();self.assertEqual(len(u.dashboard_data()['cloud']),1)
 def test_local_event_update_review(self):
  event=u.record_local(id='x',status='running');u.record_local(id=event,status='completed',input=3,output=2,total=5);u.review(event,'accepted','Independent checks');r=u.dashboard_data()['local'];self.assertEqual(len(r),1);self.assertEqual(r[0]['outcome'],'accepted')
 def test_no_transcript_content_retained(self):
  (self.home/'sessions/a.jsonl').write_text(self.base()+self.event('response_item',{'text':'SECRET_PROMPT_DO_NOT_RETAIN'})+self.usage());u.refresh();self.assertNotIn('SECRET_PROMPT',json.dumps(u.dashboard_data()))
if __name__=='__main__':unittest.main(verbosity=2)
