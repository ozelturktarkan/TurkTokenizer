from common import *
import datetime
sp=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 x=read(sp);x.update(status='MANUAL',current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,continuation_mode='manual_single_experiment',next_action='P114 single4vs8MiB capacity diagnostic, review and report',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
try:
 assert not read(sp)['active_process']
 for name in ['prepare','freeze','reference_validate','cache_checks','validate','bpe_validate','benchmark','diagnostic_panel']:
  state('P114 '+name)
  with (BASE/'results'/(name+'-console.log')).open('x',encoding='utf8') as log:subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/(name+'.py'))],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(name,'PASS',flush=True)
 state('P114 finish')
 subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts/finish.py')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
except BaseException as e:
 state('P114 diagnosis needed: '+repr(e),False);raise
