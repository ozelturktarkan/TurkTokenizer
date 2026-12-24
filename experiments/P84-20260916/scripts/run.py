from common import *
import datetime

def protect():
 out={}
 for name,base in [('P81',P81),('P82',P82),('P83',P83)]:
  rec=read(base/'release-receipt.json')
  for rel,wanted in rec['files_sha256'].items():assert sha(base/rel)==wanted,(name,rel)
  for rel,wanted in rec.get('external_files_sha256',{}).items():assert sha(Path(rel))==wanted,(name,rel)
  out[name]=dict(files=len(rec['files_sha256']),receipt_sha256=sha(base/'release-receipt.json'))
 lock=read(ROOT/'releases/p21-stable/lock.json')
 for rel,wanted in lock['files_sha256'].items():assert sha(ROOT/rel)==wanted,('P21',rel)
 out['P21']=dict(files=len(lock['files_sha256']),lock_sha256=sha(ROOT/'releases/p21-stable/lock.json'))
 return out

def run():
 from neural import Model,load_data,predict,np
 samples,meta=load_data();baseline=[]
 for seed in [8301,8302,8303]:
  old=read(P83/'results'/f'neural-{seed}.json')
  assert old['ids']==[r['id'] for r in meta['task'][1600:]]
  assert old['labels']==meta['labels'][1600:].tolist()
  for arm in ['bpe','structured']:
   model=Model(seed,arm=='structured',meta['morphemes'])
   with np.load(P83/'models'/f'{arm}-{seed}.npz') as z:
    assert set(z.files)==set(model.p)
    for k in model.p:model.p[k][...]=z[k]
   p,_=predict(model,samples[arm],list(range(1600,2000)))
   error=float(np.max(np.abs(p-np.array(old['probabilities'][arm+'_matched']))));assert error==0,error
   baseline.append(dict(seed=seed,arm=arm,max_probability_difference=error))
 write(BASE/'results/baseline-reuse-validation.json',dict(status='PASS',models=baseline))
 protocol=dict(stage='P84',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),objective='Preserve selected P82 morphology while replacing fallback runs with frozen standard BPE, then fold exactly one ASCII space into an explicit root flag.',
 arms={'strong':'P83 ordered suffix composition plus frozen 26930-vocabulary standard BPE on contiguous nonmorphological runs','space':'strong plus one preceding ASCII space stored as root prefix flag and a shared learned 24-dimensional vector','bpe':'Frozen P83 standard-BPE baseline, same seed/data/model/budget; reuse stored predictions and reload models','structured':'Frozen P83 structured-template baseline; same reuse rules'},
 train=1600,evaluation=400,evaluation_status='Repeatedly used development/evaluation comments, film-disjoint from training; not new independent generalization evidence',closed_test_used=False,seeds=[8301,8302,8303],
 classifier=dict(dimension=24,hash_buckets=8192,suffix_semantic_rows=753,attention_heads=1,batch=16,learning_rate=.003,optimizer='Adam',gradient_clip=5,full_sequence=True,prefix_extra_parameters=24),
 conditions={'fixed':'1000 updates; unequal arithmetic','primary':'Greatest complete-batch schedule prefix under the same seed-specific P83 matrix MAC budget; approximately 59.4 billion each; no early stopping'},
 accounting='MAC estimate includes padded attention/projections/backprop and local suffix recurrence. Excludes embeddings, scatter, prefix additions, softmax, nonlinearities, Adam and tokenization. Report actual wall times separately; equal MAC is not equal total compute.',
 frozen_observations_before_quality=read(BASE/'results/representation.json'),
 quality_statistics='Three-seed mean macro-F1; paired movie-cluster percentile bootstrap with 2000 replicates. Primary space-minus-bpe; secondary space-minus-strong and space-minus-P83. Reused evaluation and multiple comparisons limit conclusions.',
 invariants=['Raw UTF8 lossless','Selected ROOT/AFFIX physical IDs unchanged','P21 lock and P81/P82/P83 releases unchanged','Original fallback ID sequence intentionally replaced','Namespace tags and root prefix flag serialized and read by classifier'],
 caveats=['Custom structured input, not a drop-in flat-ID LLM tokenizer','Hashed embedding capacity and collision counts differ by representation','Small classifier, no generative LLM/perplexity/KV-cache results','No hyperparameter or threshold selection on evaluation','No retraining baseline or duplicating historical models on low-space V disk'])
 write(BASE/'protocol.json',protocol)
 external=[P82/'fixtures/corpus.json',P80/'data/task-train.json',P80/'data/task-eval.json',ROOT/'results_architecture_p56/bpe32k.json',DATA/'codec/surfaces.bin',P82/'bin/libturktokenizer_p82.rlib',P83/'data/kinds.bin',P83/'data/semantic-u16.bin',P83/'data/semantic-registry.json']
 for seed in [8301,8302,8303]:external.extend([P83/'results'/f'neural-{seed}.json']+[P83/'models'/f'{a}-{seed}.npz' for a in ['bpe','structured']])
 sources=[BASE/'protocol.json']+sorted((BASE/'scripts').glob('*.py'))+sorted((BASE/'src').glob('*.rs'))+sorted((BASE/'data').glob('*'))+[BASE/'bin/hybrid.exe']
 write(BASE/'pre-training-freeze.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={str(p.relative_to(BASE)):sha(p) for p in sources},external_files_sha256={str(p):sha(p) for p in external},protected=protect(),gradient_check=read(BASE/'results/gradient-check.json')))
 print('PRETRAINING FREEZE PASS',flush=True)
 for seed in [8301,8302,8303]:
  with (BASE/'results'/f'train-{seed}.log').open('x',encoding='utf8') as log:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(BASE/'scripts/train.py'),str(seed)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',creationflags=subprocess.CREATE_NO_WINDOW)
   for line in p.stdout:log.write(line);log.flush();print(line,end='',flush=True)
   assert p.wait()==0,('training failed',seed)
 print('ALL TRAINING COMPLETE',flush=True)
if __name__=='__main__':run()