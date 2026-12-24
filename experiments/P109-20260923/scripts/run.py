from common import *
import datetime
state_path=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 x=read(state_path);x.update(status='MANUAL',current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,continuation_mode='manual_single_experiment',next_action='P109 memory attribution diagnostic only; review then await user',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
try:
 assert not read(state_path)['active_process']
 for name in ['verify_inputs','observer_selftest','measure']:
  state('P109 '+name)
  with (BASE/'results'/(name+'-console.log')).open('x',encoding='utf8') as log:
   subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/(name+'.py'))],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(name,'PASS',flush=True)
 state('P109 finish')
 subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts/finish.py')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
except BaseException as e:
 state('P109 diagnosis needed: '+repr(e),False);raise
