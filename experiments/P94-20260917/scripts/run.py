from common import *
import datetime
state_path=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 data=read(state_path);data.update(status='ACTIVE',current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,next_action='Inspect P94 remaining cold/warm costs; choose next exact behavior-preserving experiment',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
try:
 assert read(P93/'release-receipt.json')['engineering']=='PASS'
 assert not read(state_path)['active_process'],'Existing worker must be completed before P94'
 for name in ['build.py','freeze.py','profile.py']:
  state('P94 '+name)
  with (BASE/'results'/(name.removesuffix('.py')+'-console.log')).open('x',encoding='utf8') as log:
   subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/name)],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(name,'PASS',flush=True)
 state('P94 profiling complete; inspect and seal',False)
except BaseException as e:
 state('P94 diagnosis needed: '+repr(e),False);raise
