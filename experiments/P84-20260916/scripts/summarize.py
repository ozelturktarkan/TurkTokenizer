from neural import *
import collections

def run():
 runs=[]
 for seed in SEEDS:
  new=read(BASE/'results'/f'neural-{seed}.json');old=read(P83/'results'/f'neural-{seed}.json')
  assert new['ids']==old['ids'] and new['labels']==old['labels']
  for a in ['bpe','structured']:
   new['results'][a]=old['results'][a]
   for mode in ['fixed','matched']:new['probabilities'][a+'_'+mode]=old['probabilities'][a+'_'+mode]
  runs.append(new)
 rows=read(P80/'data/task-eval.json');films=sorted({r['movie'] for r in rows});fi={f:i for i,f in enumerate(films)};gi=np.array([fi[r['movie']] for r in rows]);y=np.array(runs[0]['labels'])
 conditions={};rng=np.random.default_rng(848484)
 for mode in ['fixed','matched']:
  arms={}
  for a in ALL_ARMS:
   raw=[r['results'][a][mode] for r in runs]
   arms[a]=dict(mean_macro_f1=float(np.mean([x['metrics']['macro_f1'] for x in raw])),macro_f1_by_seed=[x['metrics']['macro_f1'] for x in raw],mean_accuracy=float(np.mean([x['metrics']['accuracy'] for x in raw])),mean_log_loss=float(np.mean([x['metrics']['log_loss'] for x in raw])),steps_by_seed=[x['steps'] for x in raw],mean_macs=float(np.mean([x['macs'] for x in raw])),mean_train_seconds=float(np.mean([x['train_seconds'] for x in raw])),parameters=runs[0]['results'][a]['parameters'],weight_bytes=runs[0]['results'][a]['weight_bytes'],source='reused P83' if a in ['bpe','structured'] else 'new P84')
  diffs={a:[] for a in ALL_ARMS if a!='space'}
  for _ in range(2000):
   w=np.bincount(rng.integers(0,len(films),size=len(films)),minlength=len(films))[gi]
   scores={a:np.mean([metrics(y,np.array(r['probabilities'][a+'_'+mode]),w)['macro_f1'] for r in runs]) for a in ALL_ARMS}
   for a in diffs:diffs[a].append(float(scores['space']-scores[a]))
  conditions[mode]=dict(arms=arms,space_minus={a:dict(point=arms['space']['mean_macro_f1']-arms[a]['mean_macro_f1'],low=float(np.quantile(v,.025)),high=float(np.quantile(v,.975))) for a,v in diffs.items()})
 samples,meta=load_data();reloads=[]
 for r in runs:
  for a in ALL_ARMS:
   model=Model(r['seed'],a!='bpe',meta['morphemes'],prefix=a=='space');path=(BASE if a in ARMS else P83)/'models'/f'{a}-{r["seed"]}.npz'
   assert sha(path)==r['results'][a]['model_sha256']
   with np.load(path) as z:
    assert set(z.files)==set(model.p)
    for k in model.p:model.p[k][...]=z[k]
   p,_=predict(model,samples[a],list(range(1600,2000)));e=float(np.max(np.abs(p-np.array(r['probabilities'][a+'_matched']))));assert e==0,e
   reloads.append(dict(arm=a,seed=r['seed'],max_probability_difference=e))
 write(BASE/'results/classification-summary.json',dict(status='PASS',conditions=conditions,reloaded_models=reloads,films=len(films),interval='Paired movie-cluster percentile bootstrap, 2000 replicates, mean of three seeds; no multiple-comparison adjustment; reused development evaluation',new_independent_accuracy_claim=False,closed_test_used=False))
 write(BASE/'results/model-accounting.json',dict(collision_inventory_includes_local_suffix_atoms=meta['collision_summary'],parameter_note='Space adds 24 learned prefix parameters. All models use 8192 hashed base embedding rows; suffix arms additionally use 753 semantic rows and local recurrence. Collisions prevent interpreting this as a full-vocabulary LLM comparison.',matched_train_metrics={str(r['seed']):{a:r['results'][a]['matched']['train_metrics'] for a in ALL_ARMS} for r in runs}))
 print(json.dumps(conditions,indent=2),flush=True)
if __name__=='__main__':run()