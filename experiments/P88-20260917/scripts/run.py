from common import *
import datetime
state_path=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 data=read(state_path);data.update(current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
try:
 for script in ['edges.py','validate.py','benchmark.py','benchmark_panel.py']:
  state('P88 '+script)
  with (BASE/'results'/(script.removesuffix('.py')+'-console.log')).open('x',encoding='utf8') as log:
   subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/script)],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(script,'PASS',flush=True)
 state('P88 checks and timings complete; seal then P89 necessary-suffix prefilter hypothesis',False)
except BaseException as e:
 state('P88 diagnosis needed: '+repr(e),False);raise