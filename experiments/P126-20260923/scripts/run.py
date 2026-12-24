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
 assert not (BASE/'controls/execution-freeze.json').exists()
 external={}
 for path in [MODEL,RUNTIME/'wikipedia-20231101-tr']:
  receipt=read(path/'download-receipt.json');external[str(path/'download-receipt.json')]=sha(path/'download-receipt.json')
  for name,h in receipt['files_sha256'].items():assert sha(path/name)==h;external[str(path/name)]=h
 for p in [RUNTIME/'install.json',ROOT/'releases/p21-stable/lock.json',ROOT/'releases/selected.json']:
  external[str(p)]=sha(p)
 old=BASE.parent/'P119-20260923';receipt=read(old/'release-receipt.json')
 for rel,h in receipt['files_sha256'].items():assert sha(old/rel)==h
 for p,h in receipt['external_files_sha256'].items():assert sha(p)==h
 external[str(old/'release-receipt.json')]=sha(old/'release-receipt.json')
 write(BASE/'controls/execution-freeze.json',dict(at=now(),protocol_sha256=sha(BASE/'controls/protocol.json'),source_sha256={p.name:sha(p)for p in sorted((BASE/'scripts').glob('*.py'))},control_sha256={p.name:sha(p)for p in sorted((BASE/'controls').iterdir())if p.is_file()},external_files_sha256=external,previous_native_receipt_validated=True))
 execute('boundary-tests','boundary_tests.py')
 prior=BASE.parent/'P123-20260923'
 for name in ['pretrained_model.py','pretrained_tests.py']:assert sha(BASE/'scripts'/name)==sha(prior/'scripts'/name)
 for name in ['model-tests-cpu','model-tests-cuda','model-tests-real']:
  path=prior/f'results/{name}.json';record=read(path);assert record['status']=='PASS'
  record.update(reused_from=str(path),reused_sha256=sha(path),reason='Identical pretrained model and test source, runtime and model snapshot; only data document boundary and Unicode fixture assertion corrected')
  write(BASE/f'results/{name}.json',record)
 log('Reused unchanged model implementation tests after hash comparison')
 execute('teacher-tests','teacher_features.py',['--self-test'])
 prior_data=BASE.parent/'P125-20260923'
 for name,h in read(prior_data/'controls/training-plan.json')['data_hashes'].items():
  assert sha(prior_data/'data'/name)==h and sha(BASE/'data'/name)==h,name
 for script in ['common.py','prepare_data.py','teacher_driver.py','teacher_features.py']:
  assert sha(prior_data/'scripts'/script)==sha(BASE/'scripts'/script),script
 write(BASE/'results/prepared-data-reuse.json',dict(status='PASS',source=str(prior_data),source_plan_sha256=sha(prior_data/'controls/training-plan.json'),all_data_file_hashes_match=True,source_prepare_and_teacher_code_identical=True,teacher_recomputed=False,quality_seen_before_amendment=False))
 log('Reused byte-identical P125 data and native teacher labels')
 protocol=read(BASE/'controls/protocol.json');arms=protocol['arms'];seeds=protocol['seeds'];plan=[]
 for i,seed in enumerate(seeds):
  order=arms[i:]+arms[:i]
  if i%2:order=list(reversed(order))
  plan.extend((a,seed)for a in order)
 write(BASE/'controls/training-plan.json',dict(order=plan,data_hashes={p.name:sha(p)for p in (BASE/'data').iterdir()if p.is_file()},eval_not_scored_until_all_trainings_complete=True))
 for arm in arms:execute('smoke-'+arm,'train_lm.py',['--arm',arm,'--seed',12399,'--smoke'])
 smoke=[read(BASE/f'results/train-{a}-12399-smoke.json')for a in arms]
 expected=read(BASE/'data/source-summary.json')['train_target_tokens']
 write(BASE/'results/runtime-projection.json',dict(status='PASS',method='TRAIN-only smoke throughput; estimate not guarantee',estimated_training_seconds=sum(expected/x['tokens_per_second']for x in smoke)*len(seeds),main_target_tokens_per_run=expected,smoke_quality_not_used_for_selection=True))
 log('PROJECTED '+str(read(BASE/'results/runtime-projection.json')))
 for arm,seed in plan:execute(f'train-{arm}-{seed}','train_lm.py',['--arm',arm,'--seed',seed])
 runs=[read(BASE/f'results/train-{a}-{s}.json')for a,s in plan]
 for s in seeds:
  group=[r for r in runs if r['seed']==s]
  for key in ['initial_state_sha256','frozen_base_before_sha256','frozen_base_after_sha256','order_sha256','steps','total_target_tokens']:
   assert len({r[key]for r in group})==1,(s,key)
  assert all(r['total_target_tokens']==expected for r in group)
 write(BASE/'results/training-equality.json',dict(status='PASS',all_12_trainings_complete=True,same_initialization_order_budget_and_frozen_base_per_seed=True,main_target_tokens_per_run=expected,eval_seen_during_training=False))
 execute('eval-base-0','evaluate_lm.py',['--arm','base','--seed',0])
 for arm,seed in plan:execute(f'eval-{arm}-{seed}','evaluate_lm.py',['--arm',arm,'--seed',seed])
 execute('statistics','statistics_report.py')
 execute('seal','seal.py')
 log(BASE.name+' COMPLETE')

if __name__=='__main__':
 try:main()
 except Exception as e:
  if not(BASE/'failure.json').exists():write(BASE/'failure.json',dict(at=now(),error=repr(e)))
  raise
