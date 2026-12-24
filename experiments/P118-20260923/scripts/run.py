from common import *
import datetime
sp=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 x=read(sp);x.update(status='MANUAL',current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,continuation_mode='manual_single_experiment',next_action='P118 sampled apply diagnosis; review then implement evidenced optimization authorized by latest user',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 tmp=sp.with_suffix('.new');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,sp)
try:
 assert not read(sp)['active_process']
 for name in ['build','freeze','diagnostic_validate','cache_checks','validate','mask_oracle','suffix_oracle_validate','bpe_validate','first_query','sampler_validate','benchmark']:
  state('P118 '+name)
  with (BASE/'results'/(name+'-console.log')).open('x',encoding='utf8') as log:subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/(name+'.py'))],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(name,'PASS',flush=True)
 state('P118 finish')
 subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts/finish.py')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
except BaseException as e:
 state('P118 diagnosis needed: '+repr(e),False);raise
