from common import *
import datetime,shutil

def protect():
 out={}
 for name,base in [('P81',P81),('P82',P82),('P83',P83),('P84',P84)]:
  rec=read(base/'release-receipt.json')
  for rel,wanted in rec['files_sha256'].items():assert sha(base/rel)==wanted,(name,rel)
  for path,wanted in rec.get('external_files_sha256',{}).items():assert sha(Path(path))==wanted,(name,path)
  out[name]=dict(files=len(rec['files_sha256']),receipt_sha256=sha(base/'release-receipt.json'))
 lock=read(ROOT/'releases/p21-stable/lock.json')
 for rel,wanted in lock['files_sha256'].items():assert sha(ROOT/rel)==wanted,('P21',rel)
 out['P21']=dict(files=len(lock['files_sha256']),lock_sha256=sha(ROOT/'releases/p21-stable/lock.json'))
 return out

def run():
 from neural import Model,load_data,predict,np
 samples,meta=load_data();baseline=[]
 for seed in [8301,8302,8303]:
  for arm,parent in [('bpe',P83),('space',P84)]:
   old=read(parent/'results'/f'neural-{seed}.json');assert old['ids']==[r['id'] for r in meta['task'][1600:]] and old['labels']==meta['labels'][1600:].tolist()
   model=Model(seed,arm!='bpe',meta['morphemes'],prefix=arm=='space')
   with np.load(parent/'models'/f'{arm}-{seed}.npz') as z:
    assert set(z.files)==set(model.p)
    for k in model.p:model.p[k][...]=z[k]
   p,_=predict(model,samples[arm],list(range(1600,2000)));err=float(np.max(np.abs(p-np.array(old['probabilities'][arm+'_matched']))));assert err==0,err
   baseline.append(dict(seed=seed,arm=arm,max_probability_difference=err))
 write(BASE/'results/baseline-reuse-validation.json',dict(status='PASS',models=baseline))
 protocol=dict(stage='P85',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),objective='Fuse each adjacent ROOT + suffix packet in frozen P84 space representation into one outer position, preserving complete recoverable P84 blocks and all raw UTF8.',
 representation='P85WRD1 tagged stream. New tag3 contains physical root ID, explicit ASCII-space prefix flag and ordered physical suffix packet. Unmatched roots and orphan suffix packets remain separate. No silent changes to P82 morphology, fallback choice, A2/A3, labels, source data or weights.',
 arms={'fused_sum':'Parameter-free local combination x=(Eroot+h_suffix)/sqrt(2); same learned parameters as P84 space. Add prefix vector afterwards.',
 'fused_proj':'Primary P85 arm. x=tanh(Eroot@R+h_suffix@T+f), R and T initialized I/sqrt(2), f=0. Add prefix vector afterwards. 1176 extra parameters.',
 'space':'Frozen P84 space baseline; matched weights and fixed/matched predictions reused with exact reproduction checks.',
 'bpe':'Frozen P83 standard BPE baseline, actual vocabulary 26930; same data/seeds/budget and exact reproduction.'},
 train=1600,evaluation=400,evaluation_status='Repeated development evaluation, film-disjoint from training; not independent new accuracy evidence',closed_test_used=False,seeds=[8301,8302,8303],
 model=dict(dimension=24,hash_buckets=8192,suffix_semantic_rows=753,attention_heads=1,batch=16,learning_rate=.003,optimizer='Adam',gradient_clip=5,full_sequence=True,early_stopping=False,hyperparameter_selection_on_eval=False),
 conditions={'fixed':'Snapshot after first 1000 updates, equal schedule, unequal arithmetic','primary':'Greatest complete-batch prefix under same P83 seed-specific approximately 59.4-billion matrix MAC budget. Includes local suffix recurrence and 2 fusion projections forward/backward.'},
 accounting='Padded attention/projections/backprop and local matrix operations counted; embeddings, nonlinearities, prefix additions, sum fusion, softmax, optimizer and tokenization excluded. Equal matrix budget is not equal total FLOP or wall time.',
 quality_statistics='Primary fused_proj minus BPE; secondary fused_proj minus space and fused_proj minus fused_sum. Three-seed mean macro-F1 and paired movie-cluster bootstrap, 2000 replicates. No multiple-testing correction; exploratory reused evaluation.',
 observed_before_training=read(BASE/'results/representation.json'),
 limitations=['Custom structured input, not plug-in flat vocabulary IDs','Wire losslessness does not imply invertible learned vectors or human morphological correctness','Small classification pilot; no generative LM, perplexity, output head, GPU or KV-cache claims','8k hashed E-table capacity; report all local atom keys and collision counts','Baseline models/data used in place to fit V disk; no retraining or copying old models'])
 write(BASE/'protocol.json',protocol)
 external=[P82/'fixtures/corpus.json',P82/'fixtures/smoke.json',P80/'data/task-train.json',P80/'data/task-eval.json',P82/'bin/libturktokenizer_p82.rlib',P83/'data/kinds.bin',P83/'data/semantic-u16.bin',P83/'data/semantic-registry.json',P84/'data/bpe.bin',P84/'data/prepared.json.gz',P84/'bin/hybrid.exe',ROOT/'results_architecture_p56/bpe32k.json']
 external.extend(sorted((P84/'src').glob('*.rs')))
 for seed in [8301,8302,8303]:
  for arm,parent in [('bpe',P83),('space',P84)]:external.extend([parent/'models'/f'{arm}-{seed}.npz',parent/'results'/f'neural-{seed}.json'])
 sources=[BASE/'protocol.json',BASE/'build.ps1']+sorted((BASE/'scripts').glob('*.py'))+sorted((BASE/'src').glob('*.rs'))+[BASE/'bin/word.exe']
 assert shutil.disk_usage(BASE).free>9*2**20,'Not enough space for six small models plus logs'
 write(BASE/'pre-training-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={str(p.relative_to(BASE)):sha(p) for p in sources},external_files_sha256={str(p):sha(p) for p in external},protected=protect(),gradient_check=read(BASE/'results/gradient-check.json')))
 print('PRETRAINING FREEZE PASS',flush=True)
 for seed in [8301,8302,8303]:
  with (BASE/'results'/f'train-{seed}.log').open('x',encoding='utf8') as log:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(BASE/'scripts/train.py'),str(seed)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',creationflags=subprocess.CREATE_NO_WINDOW)
   for line in p.stdout:log.write(line);log.flush();print(line,end='',flush=True)
   assert p.wait()==0,('training failed',seed)
 print('ALL TRAINING COMPLETE',flush=True)
if __name__=='__main__':run()