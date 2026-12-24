from common import *
import datetime
state_path=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 data=read(state_path);data.update(status='ACTIVE',current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,automation_status='ACTIVE',next_action='P93 per-request group preparation reuse; validate CRCs, scores, physical IDs and memory',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
try:
 assert read(P91/'scope-approval.json')['user_reply']=='onayla dostum tüm onayı baştan verdim ya zaten'
 assert read(P92/'release-receipt.json')['engineering']=='PASS'
 for script in ['build.py','freeze.py','feature_oracle.py','cache_checks.py','validate.py','benchmark.py','benchmark_panel.py']:
  state('P93 '+script)
  with (BASE/'results'/(script.removesuffix('.py')+'-console.log')).open('x',encoding='utf8') as log:
   subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/script)],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(script,'PASS',flush=True)
 state('P93 checks/timings complete; inspect and seal',False)
except BaseException as e:
 state('P93 diagnosis needed: '+repr(e),False);raise
