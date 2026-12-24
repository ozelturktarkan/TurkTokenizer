from common import *
import datetime

def protect():
 out={}
 for name,base in [('P81',P81),('P82',P82),('P83',P83),('P84',P84),('P85',P85)]:
  rec=read(base/'release-receipt.json')
  for rel,wanted in rec['files_sha256'].items():assert sha(base/rel)==wanted,(name,rel)
  for path,wanted in rec.get('external_files_sha256',{}).items():assert sha(Path(path))==wanted,(name,path)
  out[name]=dict(files=len(rec['files_sha256']),receipt_sha256=sha(base/'release-receipt.json'))
 lock=read(ROOT/'releases/p21-stable/lock.json')
 for rel,wanted in lock['files_sha256'].items():assert sha(ROOT/rel)==wanted,('P21',rel)
 out['P21']=dict(files=len(lock['files_sha256']),lock_sha256=sha(ROOT/'releases/p21-stable/lock.json'))
 return out

def run():
 protocol=dict(stage='P86',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),objective='Profile frozen P82 and evaluate read-only Windows mapped I/O without changing morphology or P85 representation.',status='Development engineering experiment; 14-document exploratory pilot already observed before this validation/benchmark plan.',primary='fast.exe: mapped P82 table/lexicon/codec reads and P84 postprocessing surfaces',ablation='mapped.exe: mapped P82 only, original P84 surface reader',baseline='baseline.exe: frozen P82 rlib and original P84/P85 representation sources',constraints=['No candidate/rule/score/weight/ID changes','P85 wire byte equality','No retraining or evaluation-based quality tuning','No public default change','No 10 MiB target'],candidate_cache_limit_bytes=4194304,validation=dict(fixture_documents=2084,full_baseline_audits='all 84 panel texts plus 400 existing evaluation comments',cache_disabled='12 frozen smoke texts and first 14 evaluation comments',classifier='Reuse all three fused_sum and fused_proj P85 models on 400 comments; reproduce probabilities'),benchmark=dict(e2e='14 old evaluation comments; baseline, mapped, fast, HF BPE, Rust BPE; 3 fresh processes each, rotated order; 1 first and 3 warm repeats; fixed P85 fused_sum model/BPE model per seed',panel='84 panel documents; baseline and fast; 3 fresh processes each rotated, first pass and repeat pass; cache turnover expected',cache='4 MiB candidate payload identical; no OS cache flush; first means empty application candidate cache, not cold disk',statistics='Median first-process times and median nine warm timings; descriptive local measurements, not statistical speed confidence bounds',memory='Working set/RSS and private commit measured separately; mapped file pages count toward RSS. No total RAM ceiling.'),closed_test_used=False,new_independent_accuracy_claim=False)
 write(BASE/'protocol.json',protocol)
 external={}
 for parent,patterns in [(P82,['src/*.rs','bin/libturktokenizer_p82.rlib','fixtures/corpus.json','fixtures/smoke.json']),(P84,['src/*.rs','data/bpe.bin','data/prepared.json.gz']),(P85,['src/*.rs','scripts/neural.py','models/*.npz','results/neural-*.json']),(P83,['data/kinds.bin','data/semantic-u16.bin','data/semantic-registry.json','models/bpe-*.npz','results/neural-*.json']),(P80,['data/task-eval.json'])]:
  for pattern in patterns:
   for p in sorted(parent.glob(pattern)):external[str(p)]=sha(p)
 for p in sorted(DATA.rglob('*')):
  if p.is_file():external[str(p)]=sha(p)
 external[str(ROOT/'results_architecture_p56/bpe32k.json')]=sha(ROOT/'results_architecture_p56/bpe32k.json')
 files={str(p.relative_to(BASE)).replace('\\','/'):sha(p) for folder in ['src','bin'] for p in sorted((BASE/folder).rglob('*')) if p.is_file()}
 files['protocol.json']=sha(BASE/'protocol.json')
 write(BASE/'pre-validation-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256=files,external_files_sha256=external,protected=protect()))
 print('P86 source/data freeze complete',len(files),len(external),flush=True)
if __name__=='__main__':run()