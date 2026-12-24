from common import *
from run import protect
import datetime,shutil

def run():
 pre=read(BASE/'pre-training-freeze.json')
 for rel,wanted in pre['files_sha256'].items():assert sha(BASE/rel)==wanted,('frozen source changed',rel)
 for name,wanted in pre['external_files_sha256'].items():assert sha(Path(name))==wanted,('frozen external changed',name)
 protected=protect()
 for name in ['native-validation','representation','gradient-check','baseline-reuse-validation','classification-summary','model-accounting','diagnostics','exploratory-simple-comparison']:
  assert read(BASE/'results'/f'{name}.json')['status']=='PASS',name
 cs=read(BASE/'results/classification-summary.json');assert len(cs['reloaded_models'])==12 and len(cs['budget_checks'])==6
 independent=[]
 import numpy as np
 for seed in [8301,8302,8303]:
  for parent,arms in [(BASE,['fused_sum','fused_proj']),(P84,['space']),(P83,['bpe'])]:
   r=read(parent/'results'/f'neural-{seed}.json')
   for arm in arms:
    modelpath=parent/'models'/f'{arm}-{seed}.npz';assert sha(modelpath)==r['results'][arm]['model_sha256']
    with np.load(modelpath) as z:assert all(z[k].dtype==np.float32 for k in z.files)
    for mode in ['fixed','matched']:
     cm=[[0,0],[0,0]];ps=r['probabilities'][arm+'_'+mode];assert len(ps)==400
     for gold,p in zip(r['labels'],ps):cm[int(gold)][int(p>=.5)]+=1
     f1=sum(2*cm[i][i]/(sum(cm[i])+cm[0][i]+cm[1][i]) for i in [0,1])/2;assert abs(f1-r['results'][arm][mode]['metrics']['macro_f1'])<1e-12
     independent.append(dict(seed=seed,arm=arm,mode=mode,macro_f1=f1))
  for arm in ['bpe','bpe_rust','space','fused_sum','fused_proj']:
   b=read(BASE/'results'/f'benchmark-{arm}-{seed}.json');assert len(b['timings'])==4 and all(t['probability_max_error']<1e-5 for t in b['timings'])
 summary=read(BASE/'summary.json');assert summary['status']=='COMPLETE'
 for g,v in summary['positions'].items():assert v['p85_positions']<v['bpe_positions'] and v['more_than_bpe']==0 and v['p85_wire_bytes']<v['p84_wire_bytes']
 account=read(BASE/'results/model-accounting.json')['collision_inventory_includes_all_local_atoms'];assert account['space']==account['fused_sum']==account['fused_proj']
 note=ROOT/'DEVAM-NOKTASI-P85.md';assert note.exists()
 write(BASE/'results/final-audit.json',dict(status='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pretraining_files_verified=len(pre['files_sha256']),external_inputs_verified=len(pre['external_files_sha256']),protected=protected,independent_metric_checks=independent,all_models_f32=True,benchmark_processes=15,benchmark_phases=60,temporary_files=[str(p.relative_to(BASE)) for p in (BASE/'tmp').rglob('*') if p.is_file()],free_v_mib=shutil.disk_usage(BASE).free/2**20))
 external=dict(pre['external_files_sha256']);external[str(note)]=sha(note)
 for p in sorted(DATA.rglob('*')):
  if p.is_file():external[str(p)]=sha(p)
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P85',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256=external,preserved_receipts=protected,public_default_changed=False,fewer_outer_positions_than_bpe_on_measured_corpora=True,accuracy_superiority_demonstrated=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False))
 rec=read(BASE/'release-receipt.json')
 for rel,wanted in rec['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for name,wanted in rec['external_files_sha256'].items():assert sha(Path(name))==wanted,name
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),files=len(files),external=len(external),experiment_total_bytes=sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()),free_v_mib=shutil.disk_usage(BASE).free/2**20,protected=protected),indent=2),flush=True)
if __name__=='__main__':run()