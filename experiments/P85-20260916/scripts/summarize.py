from neural import *
import statistics

def run():
 runs=[]
 for seed in SEEDS:
  new=read(BASE/'results'/f'neural-{seed}.json')
  for a,parent in [('bpe',P83),('space',P84)]:
   old=read(parent/'results'/f'neural-{seed}.json');assert old['ids']==new['ids'] and old['labels']==new['labels'];new['results'][a]=old['results'][a]
   for mode in ['fixed','matched']:new['probabilities'][a+'_'+mode]=old['probabilities'][a+'_'+mode]
  runs.append(new)
 rows=read(P80/'data/task-eval.json');films=sorted({r['movie'] for r in rows});fi={f:i for i,f in enumerate(films)};gi=np.array([fi[r['movie']] for r in rows]);y=np.array(runs[0]['labels']);rng=np.random.default_rng(858585);conditions={}
 for mode in ['fixed','matched']:
  arms={}
  for a in ALL_ARMS:
   raw=[r['results'][a][mode] for r in runs]
   arms[a]=dict(mean_macro_f1=float(np.mean([v['metrics']['macro_f1'] for v in raw])),macro_f1_by_seed=[v['metrics']['macro_f1'] for v in raw],mean_accuracy=float(np.mean([v['metrics']['accuracy'] for v in raw])),mean_log_loss=float(np.mean([v['metrics']['log_loss'] for v in raw])),steps_by_seed=[v['steps'] for v in raw],mean_macs=float(np.mean([v['macs'] for v in raw])),mean_train_seconds=float(np.mean([v['train_seconds'] for v in raw])),mean_tensor_prepare_seconds=float(np.mean([v['batch_prepare_seconds'] for v in raw])),parameters=runs[0]['results'][a]['parameters'],weight_bytes=runs[0]['results'][a]['weight_bytes'],source='new P85' if a in ARMS else 'reused P83/P84')
  diffs={a:[] for a in ALL_ARMS if a!='fused_proj'}
  for _ in range(2000):
   w=np.bincount(rng.integers(0,len(films),size=len(films)),minlength=len(films))[gi]
   score={a:np.mean([metrics(y,np.array(r['probabilities'][a+'_'+mode]),w)['macro_f1'] for r in runs]) for a in ALL_ARMS}
   for a in diffs:diffs[a].append(float(score['fused_proj']-score[a]))
  conditions[mode]=dict(arms=arms,fused_proj_minus={a:dict(point=arms['fused_proj']['mean_macro_f1']-arms[a]['mean_macro_f1'],low=float(np.quantile(v,.025)),high=float(np.quantile(v,.975))) for a,v in diffs.items()})
 samples,meta=load_data();reloads=[];budget=[]
 for r in runs:
  sched=schedule(r['seed'],meta['task'])
  for a in ALL_ARMS:
   fusion=a.removeprefix('fused_') if a in ARMS else None;model=Model(r['seed'],a!='bpe',meta['morphemes'],prefix=a!='bpe',fusion=fusion)
   parent=BASE if a in ARMS else P84 if a=='space' else P83;path=parent/'models'/f'{a}-{r["seed"]}.npz';assert sha(path)==r['results'][a]['model_sha256']
   with np.load(path) as z:
    assert set(z.files)==set(model.p)
    for k in model.p:model.p[k][...]=z[k]
   p,_=predict(model,samples[a],list(range(1600,2000)));error=float(np.max(np.abs(p-np.array(r['probabilities'][a+'_matched']))));assert error==0,error
   reloads.append(dict(arm=a,seed=r['seed'],max_probability_difference=error))
   if a in ARMS:
    m=r['results'][a]['matched'];used=sum(macs(samples[a],ix,True,fusion) for ix in sched[:m['steps']]);assert used==m['macs'] and used<=m['budget']<used+macs(samples[a],sched[m['steps']],True,fusion)
    assert sum(macs(samples[a],ix,True,fusion) for ix in sched[:1000])==r['results'][a]['fixed']['macs']
    budget.append(dict(seed=r['seed'],arm=a,steps=m['steps'],fraction=m['budget_fraction']))
 write(BASE/'results/classification-summary.json',dict(status='PASS',conditions=conditions,reloaded_models=reloads,budget_checks=budget,films=len(films),interval='Paired movie-cluster percentile bootstrap, 2000 replicates; mean of three seeds. Reused development evaluation, unadjusted intervals.',new_independent_accuracy_claim=False,closed_test_used=False))
 write(BASE/'results/model-accounting.json',dict(status='PASS',collision_inventory_includes_all_local_atoms=meta['collision_summary'],matched_train_metrics={str(r['seed']):{a:r['results'][a]['matched']['train_metrics'] for a in ALL_ARMS} for r in runs},fusion_parameter_extra={'fused_sum':0,'fused_proj':1176}))
 print(json.dumps(conditions,indent=2),flush=True)
if __name__=='__main__':run()