from neural import *
import datetime

def run():
 # Added after seeing the training runs to describe the simple-fusion result.
 # This is not the preregistered primary comparison and does not change models.
 rows=read(P80/'data/task-eval.json');films=sorted({r['movie'] for r in rows});fi={v:i for i,v in enumerate(films)};gi=np.array([fi[r['movie']] for r in rows]);y=np.array([r['label'] for r in rows]);rng=np.random.default_rng(850085);out={}
 for mode in ['fixed','matched']:
  p={a:[] for a in ['fused_sum','bpe','space']}
  for seed in SEEDS:
   for a,parent in [('fused_sum',BASE),('bpe',P83),('space',P84)]:p[a].append(np.array(read(parent/'results'/f'neural-{seed}.json')['probabilities'][a+'_'+mode]))
  scores={a:np.mean([metrics(y,v)['macro_f1'] for v in vals]) for a,vals in p.items()};diffs={'bpe':[],'space':[]}
  for _ in range(2000):
   w=np.bincount(rng.integers(0,len(films),size=len(films)),minlength=len(films))[gi];score={a:np.mean([metrics(y,v,w)['macro_f1'] for v in vals]) for a,vals in p.items()}
   for a in diffs:diffs[a].append(float(score['fused_sum']-score[a]))
  out[mode]={a:dict(point=float(scores['fused_sum']-scores[a]),low=float(np.quantile(v,.025)),high=float(np.quantile(v,.975))) for a,v in diffs.items()}
 write(BASE/'results/exploratory-simple-comparison.json',dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status='PASS',pre_registered_primary=False,added_after_training_results_seen=True,models_or_protocol_changed=False,note='Descriptive paired movie-cluster bootstrap, 2000 replicates. Additional contrasts prompted by simple-fusion results; exploratory and unadjusted. Primary remains fused_proj minus BPE.',conditions=out))
 print(json.dumps(out),flush=True)
if __name__=='__main__':run()