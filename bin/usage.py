#!/usr/bin/env python3
"""Local-only token telemetry. Does not retain prompts, code or transcript text."""
import argparse,collections,datetime as dt,fcntl,json,os,sqlite3,sys,tempfile,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STATE=Path(os.environ.get('SECOND_BRAIN_USAGE_HOME',str(Path.home() / 'Library/Application Support/Local Agent Setup' if sys.platform == 'darwin' else Path.home() / '.local/state/local-agent-setup')))/'state'; DB=STATE/'usage.sqlite3'; ZONE=os.environ.get('SECOND_BRAIN_TIMEZONE','UTC')
KEYS=['input_tokens','cached_input_tokens','cache_write_input_tokens','output_tokens','reasoning_output_tokens','total_tokens']
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def connect():
 STATE.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(str(DB),timeout=30);c.row_factory=sqlite3.Row
 c.executescript('''PRAGMA journal_mode=WAL;
 CREATE TABLE IF NOT EXISTS cloud(id TEXT PRIMARY KEY,source_file TEXT,ts TEXT,thread TEXT,session TEXT,project TEXT,model TEXT,kind TEXT,input INTEGER,cached INTEGER,output INTEGER,reasoning INTEGER,total INTEGER,quality TEXT);
 CREATE TABLE IF NOT EXISTS scanned(path TEXT PRIMARY KEY,size INTEGER,mtime INTEGER);
 CREATE TABLE IF NOT EXISTS local(id TEXT PRIMARY KEY,ts TEXT,thread TEXT,project TEXT,model TEXT,label TEXT,status TEXT,input INTEGER,output INTEGER,total INTEGER,elapsed REAL,finish TEXT,outcome TEXT,checks TEXT,source TEXT,reason TEXT);
 CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY,ts TEXT,thread TEXT,project TEXT,route TEXT,reason TEXT);
 CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT);''')
 return c

def record_local(**data):
 row={'id':data.get('id') or uuid.uuid4().hex,'ts':data.get('ts') or now(),'thread':data.get('thread') or os.getenv('CODEX_THREAD_ID') or os.getenv('CODEX_SESSION_ID') or os.getenv('CLAUDE_SESSION_ID') or 'unattributed','project':data.get('project') or Path.cwd().name,'model':data.get('model','local-coder'),'label':str(data.get('label','Coding proposal'))[:160],'status':data.get('status','completed'),'input':data.get('input'),'output':data.get('output'),'total':data.get('total'),'elapsed':data.get('elapsed'),'finish':data.get('finish'),'outcome':data.get('outcome','pending review'),'checks':data.get('checks',''),'source':data.get('source','local-code helper'),'reason':str(data.get('reason','Bounded implementation'))[:240]}
 with connect() as c:c.execute('INSERT OR REPLACE INTO local VALUES('+','.join('?' for _ in row)+')',list(row.values()))
 return row['id']

def review(event_id,outcome,checks):
 with connect() as c:
  cur=c.execute('UPDATE local SET outcome=?,checks=? WHERE id=?',(outcome,checks[:400],event_id))
  if cur.rowcount!=1:raise ValueError('Unknown local event id')

def decision(route,reason):
 with connect() as c:c.execute('INSERT INTO decisions VALUES(?,?,?,?,?,?)',(uuid.uuid4().hex,now(),os.getenv('CODEX_THREAD_ID') or os.getenv('CODEX_SESSION_ID') or 'unattributed',Path.cwd().name,route,reason[:240]))

def source_kind(meta,model):
 source=meta.get('source')
 if str(meta.get('model_provider','')).lower() in {'ollama','lmstudio','lm-studio'}:return 'local-provider'
 if 'auto-review' in model or 'guardian' in json.dumps(source):return 'system'
 if isinstance(source,dict) and 'subagent' in source:return 'subagent'
 return 'assistant'

def num(d,key):
 value=d.get(key,0)
 return max(0,int(value)) if isinstance(value,(int,float)) else 0

def parse_file(path):
 meta={};model='unknown';turn='';records=[];fallback=[];last={k:0 for k in KEYS};seen=set();warnings=0
 with path.open('rb') as f:
  for line in f:
   try:r=json.loads(line)
   except (ValueError,UnicodeError):warnings+=1;continue
   payload=r.get('payload',{});typ=r.get('type');ts=r.get('timestamp',now())
   if not isinstance(payload,dict):continue
   if typ=='session_meta':meta=payload
   elif typ=='turn_context':model=payload.get('model') or model;turn=payload.get('turn_id') or turn
   elif typ=='token_usage_record' and isinstance(payload.get('usage'),dict):
    usage=payload['usage'];uid=payload.get('response_id') or str(r.get('ordinal') or len(records))
    sid=str(meta.get('id') or path.stem)
    eventid='record:'+uid+':'+sid
    if eventid in seen:continue
    seen.add(eventid)
    records.append((eventid,str(path),ts,str(payload.get('thread_id') or meta.get('session_id') or sid),sid,Path(meta.get('cwd') or 'unknown').name,model,source_kind(meta,model),num(usage,'input_tokens'),num(usage,'cached_input_tokens'),num(usage,'output_tokens'),num(usage,'reasoning_output_tokens'),num(usage,'total_tokens'),'response record'))
   elif typ=='event_msg' and payload.get('type')=='token_count':
    info=payload.get('info') or {};total=info.get('total_token_usage')
    if not isinstance(total,dict):continue
    current={k:num(total,k) for k in KEYS}
    if current['total_tokens']==last['total_tokens']:continue
    if current['total_tokens']<last['total_tokens']:last={k:0 for k in KEYS}
    delta={k:max(0,current[k]-last[k]) for k in KEYS}
    if not fallback and last['total_tokens']==0 and isinstance(info.get('last_token_usage'),dict):delta={k:num(info['last_token_usage'],k) for k in KEYS}
    last=current
    sid=str(meta.get('id') or path.stem)
    fallback.append(('fallback:'+sid+':'+str(len(fallback)),str(path),ts,str(meta.get('session_id') or sid),sid,Path(meta.get('cwd') or 'unknown').name,model,source_kind(meta,model),delta['input_tokens'],delta['cached_input_tokens'],delta['output_tokens'],delta['reasoning_output_tokens'],delta['total_tokens'],'cumulative delta'))
 return records if records else fallback,warnings

def refresh():
 STATE.mkdir(parents=True,exist_ok=True)
 with (STATE/'collector.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  home=Path(os.environ.get('CODEX_HOME',str(Path.home() / '.codex')))
  files=[p for folder in ['sessions','archived_sessions'] for p in (home/folder).rglob('*.jsonl') if not p.is_symlink()]
  imported=0;errors=[]
  with connect() as c:
   for p in files:
    try:
     st=p.stat();old=c.execute('SELECT size,mtime FROM scanned WHERE path=?',(str(p),)).fetchone()
     if old and old['size']==st.st_size and old['mtime']==st.st_mtime_ns:continue
     rows,warnings=parse_file(p)
     c.execute('DELETE FROM cloud WHERE source_file=?',(str(p),))
     c.executemany('INSERT OR REPLACE INTO cloud VALUES('+','.join('?'*14)+')',rows)
     c.execute('INSERT OR REPLACE INTO scanned VALUES(?,?,?)',(str(p),st.st_size,st.st_mtime_ns));imported+=1
     if warnings:errors.append(p.name+': '+str(warnings)+' unreadable/partial records; retry next refresh')
    except (OSError,ValueError) as e:errors.append(p.name+': '+str(e))
   c.execute('INSERT OR REPLACE INTO meta VALUES(?,?)',('refreshed',now()))
   c.execute('INSERT OR REPLACE INTO meta VALUES(?,?)',('coverage',json.dumps({'session_files':len(files),'changed_files':imported,'errors':errors[:20]})))
  snapshot=dashboard_data()
  path=STATE.parent/'data.json';tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(snapshot,ensure_ascii=False));os.replace(tmp,path)
  return {'refreshed':snapshot['refreshed'],'cloud_requests':len(snapshot['cloud']),'local_calls':len(snapshot['local']),'files':len(files),'errors':errors[:20]}

def dashboard_data():
 with connect() as c:
  cloud=[dict(r) for r in c.execute('SELECT id,ts,thread,session,project,model,kind,input,cached,output,reasoning,total,quality FROM cloud ORDER BY ts')]
  local=[dict(r) for r in c.execute('SELECT * FROM local ORDER BY ts')]
  decisions=[dict(r) for r in c.execute('SELECT * FROM decisions ORDER BY ts')]
  m={r['key']:r['value'] for r in c.execute('SELECT * FROM meta')}
 return {'version':1,'timezone':ZONE,'refreshed':m.get('refreshed'),'coverage':json.loads(m.get('coverage','{}')),'cloud':cloud,'local':local,'decisions':decisions,'notes':['Cloud usage comes from locally available Codex rollout logs; missing or remote-only chats are not included.','Primary assistant, subagents and automatic review overhead are separate categories.','Input includes cached input; reasoning is a subset of output. Do not add those subsets twice.','Local usage comes from the helper API and recognized Codex local-provider logs. Direct LM Studio chats are not automatically captured.','Cross-model token counts use different tokenizers. Local output is not measured cloud-token savings. Dollar savings cannot be inferred from a subscription or these counts.','Background refresh requires an explicitly installed scheduler. The local dashboard also refreshes on request.']}

def serve(port=8768):
 from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
 from urllib.parse import urlsplit
 allowed={f'127.0.0.1:{port}',f'localhost:{port}'}
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*a):pass
  def do_GET(self):
   if self.headers.get('Host') not in allowed:self.send_error(403);return
   origin=self.headers.get('Origin')
   if origin and urlsplit(origin).netloc not in allowed:self.send_error(403);return
   path=urlsplit(self.path).path
   try:
    if path=='/api/usage':refresh();body=json.dumps(dashboard_data()).encode();kind='application/json'
    elif path=='/health':body=b'{"ok":true}';kind='application/json'
    else:
     routes={'/':'index.html','/index.html':'index.html','/app.js':'app.js','/aggregate.js':'aggregate.js','/style.css':'style.css'}
     if path not in routes:self.send_error(404);return
     f=ROOT/'usage-dashboard'/routes[path];body=f.read_bytes();kind={'.html':'text/html','.js':'text/javascript','.css':'text/css'}[f.suffix]
    self.send_response(200);self.send_header('Content-Type',kind+'; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'");self.end_headers();self.wfile.write(body)
   except Exception as e:self.send_error(500,'Local telemetry refresh failed')
 print('Usage dashboard: http://127.0.0.1:'+str(port),flush=True)
 ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
 sub.add_parser('refresh');q=sub.add_parser('serve');q.add_argument('--port',type=int,default=8768)
 q=sub.add_parser('review');q.add_argument('event_id');q.add_argument('--outcome',required=True,choices=['accepted','revised','rejected','failed']);q.add_argument('--checks',default='')
 q=sub.add_parser('decision');q.add_argument('route',choices=['local','cloud']);q.add_argument('--reason',required=True)
 a=p.parse_args()
 if a.command=='refresh':print(json.dumps(refresh(),indent=2))
 elif a.command=='serve':serve(a.port)
 elif a.command=='review':review(a.event_id,a.outcome,a.checks);print('Recorded review outcome.')
 elif a.command=='decision':decision(a.route,a.reason);print('Recorded routing decision.')
if __name__=='__main__':main()
