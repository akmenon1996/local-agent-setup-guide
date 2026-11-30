#!/usr/bin/env python3
"""Prepare an isolated macOS runtime and LaunchAgent files; never install/start them."""
import argparse,os,plistlib,shlex,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def prepare(base,output,port=8768):
    if not 1024<=port<=65535:raise ValueError('Choose an unprivileged port from 1024 to 65535')
    base=Path(base).expanduser().resolve();output=Path(output).expanduser().resolve()
    runtime=base/'runtime';state=base/'state'
    for p in [runtime/'bin',runtime/'usage-dashboard',state,output]:p.mkdir(parents=True,exist_ok=True)
    base.chmod(0o700);state.chmod(0o700)
    shutil.copy2(ROOT/'bin/usage.py',runtime/'bin/usage.py')
    for name in ['index.html','app.js','aggregate.js','style.css']:shutil.copy2(ROOT/'usage-dashboard'/name,runtime/'usage-dashboard'/name)
    env={'SECOND_BRAIN_USAGE_HOME':str(base),'CODEX_HOME':os.environ.get('CODEX_HOME',str(Path.home()/'.codex')),'SECOND_BRAIN_TIMEZONE':os.environ.get('SECOND_BRAIN_TIMEZONE','UTC')}
    definitions=[('org.localagentsetup.dashboard',['serve','--port',str(port)],{'RunAtLoad':True,'KeepAlive':True}),('org.localagentsetup.refresh',['refresh'],{'StartInterval':3600,'RunAtLoad':True})]
    paths=[]
    for label,args,timing in definitions:
        data={'Label':label,'ProgramArguments':[sys.executable,str(runtime/'bin/usage.py'),*args],'WorkingDirectory':str(runtime),'EnvironmentVariables':env,'StandardOutPath':str(state/(label+'.log')),'StandardErrorPath':str(state/(label+'-error.log')),**timing}
        path=output/(label+'.plist');path.write_bytes(plistlib.dumps(data));paths.append(path)
    return paths
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--base',default=os.environ.get('SECOND_BRAIN_USAGE_HOME',str(Path.home()/'Library/Application Support/Local Agent Setup')));p.add_argument('--output-dir',default=str(ROOT/'generated'));p.add_argument('--port',type=int,default=8768);a=p.parse_args()
    if sys.platform!='darwin':p.error('This background-service recipe targets macOS; use foreground mode on other platforms')
    paths=prepare(a.base,a.output_dir,a.port)
    print('Prepared files only. To install explicitly, inspect these definitions, then run:')
    print('mkdir -p "$HOME/Library/LaunchAgents"')
    for path in paths:
        dest=Path.home()/'Library/LaunchAgents'/path.name
        print('cp '+shlex.quote(str(path))+' '+shlex.quote(str(dest)))
        print('launchctl bootstrap gui/$(id -u) '+shlex.quote(str(dest)))
    print('To stop/remove: launchctl bootout gui/$(id -u)/LABEL for each label, then remove its plist from ~/Library/LaunchAgents. Runtime/data stay available for backup.')
