from common import *
import datetime
state_path=BASE.parent/'autonomous-state.json';started=datetime.datetime.now(datetime.timezone.utc).isoformat()
def state(phase,active=True):
 d=read(state_path);d.update(status='ACTIVE',current_experiment=str(BASE),current_phase=phase,active_process=dict(driver_pid=os.getpid(),started_utc=started) if active else None,automation_status='PAUSED',continuation_mode='experiment_completion',next_action='P105 measure search rule sub-stages in a diagnostic copy, with unchanged production controls and separate BPE benchmark',updated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat());tmp=state_path.with_suffix('.new');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8');os.replace(tmp,state_path)
try:
 assert read(PREV/'release-receipt.json')['engineering']=='PASS'
 assert not read(state_path)['active_process']
 for script in ['instrument.py','build.py','freeze.py','profile.py','benchmark.py']:
  state('P105 '+script)
  with (BASE/'results'/(script.removesuffix('.py')+'-console.log')).open('x',encoding='utf8') as log:
   subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts'/script)],stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  print(script,'PASS',flush=True)
 state('P105 sealing validated profile and controls')
 subprocess.run([sys.executable,'-B','-X','utf8',str(BASE/'scripts/finish.py')],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
except BaseException as e:
 state('P105 diagnosis needed: '+repr(e),False);raise
