from common import *
from freeze import protect
import datetime,shutil

def run():
 pre=read(BASE/'pre-validation-freeze.json');measured=read(BASE/'measurement-scripts-freeze.json')
 for bundle in [pre,measured]:
  for rel,wanted in bundle['files_sha256'].items():assert sha(BASE/rel)==wanted,('frozen source changed',rel)
  for path,wanted in bundle.get('external_files_sha256',{}).items():assert sha(Path(path))==wanted,('external changed',path)
 for name in ['behavior-validation','classifier-reuse','source-validation','reader-tests']:
  assert read(BASE/'results'/f'{name}.json')['status']=='PASS',name
 s=read(BASE/'summary.json');assert s['status']=='COMPLETE' and not s['public_default_changed'] and not s['new_independent_accuracy_claim'];assert s['validation']['exact_full_audits']==484 and s['validation']['exact_wire_documents']==2084
 assert len(read(BASE/'results/classifier-reuse.json')['models'])==6
 for arm in ['baseline','mapped','fast','bpe','bpe_rust']:
  for seed in [8301,8302,8303]:
   b=read(BASE/'results'/f'benchmark-{arm}-{seed}.json');assert len(b['timings'])==4;assert all(t['probability_max_error']<1e-5 for t in b['timings'])
 for arm in ['baseline','fast']:
  for i in range(3):assert len(read(BASE/'results'/f'panel-{arm}-{i}.json')['runs'])==2
 protected=protect();note=ROOT/'DEVAM-NOKTASI-P86.md';assert note.exists();assert (BASE/'REPORT.md').exists()
 write(BASE/'results/final-audit.json',dict(status='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),frozen_sources_verified=len(pre['files_sha256']),external_inputs_verified=len(pre['external_files_sha256']),measurement_scripts_verified=len(measured['files_sha256']),protected=protected,benchmark_processes=21,benchmark_phases=72,temporary_files=[str(p.relative_to(BASE)) for p in (BASE/'tmp').rglob('*') if p.is_file()],free_v_mib=shutil.disk_usage(BASE).free/2**20))
 external=dict(pre['external_files_sha256']);external[str(note)]=sha(note)
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for p in sorted(BASE.rglob('*')) if p.is_file() and p.name!='release-receipt.json'}
 write(BASE/'release-receipt.json',dict(stage='P86',status='COMPLETE',engineering='PASS',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256=external,preserved_receipts=protected,public_default_changed=False,exact_physical_id_documents=2084,exact_full_audits=484,all_six_models_probability_difference=0,speed_memory_tradeoff=True,accuracy_superiority_demonstrated=False,bpe_overall_superiority_demonstrated=False,new_independent_accuracy_claim=False,closed_test_used=False))
 rec=read(BASE/'release-receipt.json')
 for rel,wanted in rec['files_sha256'].items():assert sha(BASE/rel)==wanted,rel
 for path,wanted in rec['external_files_sha256'].items():assert sha(Path(path))==wanted,path
 print(json.dumps(dict(status='PASS',receipt_sha256=sha(BASE/'release-receipt.json'),files=len(files),external=len(external),experiment_total_bytes=sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file()),free_v_mib=shutil.disk_usage(BASE).free/2**20,protected=protected),indent=2),flush=True)
if __name__=='__main__':run()