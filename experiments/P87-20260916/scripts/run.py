from common import *
import datetime
state_path=BASE.parent/'autonomous-state.json'
def state(phase,active=True):
 data=read(state_path);data.update(current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
try:
 for script in ['pilot.py','validate.py','benchmark.py']:
  state('P87 '+script)
  with (BASE/'results'/(script.removesuffix('.py')+'-console.log')).open('x',encoding='utf8') as log:
   subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/script)],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(script,'PASS',flush=True)
 state('P87 validation and timings complete; summarize, seal, continue P88',False)
except BaseException as e:
 state('P87 driver requires diagnosis: '+repr(e),False);raise