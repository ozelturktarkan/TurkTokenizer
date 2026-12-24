from common import *
import subprocess,time
def execute(name,script,args=()):
 path=BASE/'logs'/(name+'.log');log('START '+name);started=time.perf_counter()
 env=os.environ.copy();env.pop('PYTHONPATH',None)
 with path.open('xb')as f:
  proc=subprocess.run([str(PYTHON),'-B','-X','utf8',str(BASE/'scripts'/script),*map(str,args)],env=env,cwd=str(BASE),stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if proc.returncode:raise RuntimeError(f'{name} failed {proc.returncode}: {path}')
 log(f'END {name} seconds={time.perf_counter()-started:.1f}')
def main():
 assert read(BASE.parent/'completion-controller-v1/control.json').get('manual_experiment')==str(BASE)
 assert not(BASE/'controls/execution-freeze.json').exists()
 recovery=read(BASE/'controls/evaluation-recovery.json'); old=Path(recovery['source_experiment'])
 for p,h in recovery['source_files_sha256'].items():assert sha(p)==h,p
 for p,h in recovery['copied_files_sha256'].items():assert sha(BASE/p)==h,p
 assert sha(BASE/'controls/protocol.json')==recovery['source_training_protocol_sha256']
 assert sha(BASE/'controls/training-plan.json')==recovery['source_training_plan_sha256']
 previous=read(BASE/'controls/p126-execution-freeze.json')
 for name,h in previous['source_sha256'].items():assert sha(old/'scripts'/name)==h,name
 for name,h in previous['control_sha256'].items():assert sha(old/'controls'/name)==h,name
 external=dict(previous['external_files_sha256']);external.update(recovery['source_files_sha256'])
 for p,h in external.items():assert sha(p)==h,p
 for name,h in read(BASE/'controls/training-plan.json')['data_hashes'].items():assert sha(BASE/'data'/name)==h,name
 for arm,seed in read(BASE/'controls/training-plan.json')['order']:
  r=read(BASE/f'results/train-{arm}-{seed}.json');assert r['status']=='PASS'
  assert r['frozen_base_before_sha256']==r['frozen_base_after_sha256']
  assert sha(BASE/f'models/{arm}-{seed}.pt')==sha(old/f'models/{arm}-{seed}.pt')
 assert read(BASE/'results/training-equality.json')['status']=='PASS'
 write(BASE/'controls/execution-freeze.json',dict(at=now(),protocol_sha256=sha(BASE/'controls/protocol.json'),source_sha256={p.name:sha(p)for p in sorted((BASE/'scripts').glob('*.py'))},control_sha256={p.name:sha(p)for p in sorted((BASE/'controls').iterdir())if p.is_file()},external_files_sha256=external,previous_native_receipt_validated=True))
 write(BASE/'results/training-reuse.json',dict(status='PASS',source=str(old),checkpoints=12,all_copied_inputs_and_outputs_byte_identical=True,training_repeated=False,source_failure_preserved=True))
 execute('evaluation-preflight','evaluation_preflight.py')
 execute('eval-base-0','evaluate_lm.py',['--arm','base','--seed',0])
 for arm,seed in read(BASE/'controls/training-plan.json')['order']:execute(f'eval-{arm}-{seed}','evaluate_lm.py',['--arm',arm,'--seed',seed])
 execute('statistics','statistics_report.py')
 execute('seal','seal.py')
 log(BASE.name+' COMPLETE')
if __name__=='__main__':
 try:main()
 except Exception as e:
  if not(BASE/'failure.json').exists():write(BASE/'failure.json',dict(at=now(),error=repr(e)))
  raise
