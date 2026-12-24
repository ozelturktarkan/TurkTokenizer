from common import *
from neural import metrics,ARMS,SEEDS,load_data,Model,make_batch,predict
import numpy as np,statistics
def run():
 runs=[read(BASE/"results"/f"neural-{seed}.json") for seed in SEEDS]
 assert all(r["ids"]==runs[0]["ids"] for r in runs)
 y=np.array(runs[0]["labels"]);rows=read(P80/"data/task-eval.json");films=sorted({r["movie"] for r in rows});fi={f:i for i,f in enumerate(films)};gi=np.array([fi[r["movie"]] for r in rows])
 summary={};rng=np.random.default_rng(838383)
 for mode in ["fixed","matched"]:
  arms={}
  for arm in ARMS:
   raw=[r["results"][arm][mode] for r in runs]
   arms[arm]=dict(mean_macro_f1=float(np.mean([v["metrics"]["macro_f1"] for v in raw])),macro_f1_by_seed=[v["metrics"]["macro_f1"] for v in raw],
    mean_accuracy=float(np.mean([v["metrics"]["accuracy"] for v in raw])),mean_log_loss=float(np.mean([v["metrics"]["log_loss"] for v in raw])),
    steps_by_seed=[v["steps"] for v in raw],mean_train_seconds=float(np.mean([v["train_seconds"] for v in raw])),mean_tensor_prepare_seconds=float(np.mean([v["batch_prepare_seconds"] for v in raw])),
    mean_macs=float(np.mean([v["macs"] for v in raw])),parameters=runs[0]["results"][arm]["parameters"],weight_bytes=runs[0]["results"][arm]["weight_bytes"],
    mean_forward_evaluation_seconds=float(np.mean([v["forward_evaluation_seconds"] for v in raw])))
  diffs={a:[] for a in ARMS if a!="structured"}
  for _ in range(2000):
   weight=np.bincount(rng.integers(0,len(films),size=len(films)),minlength=len(films))[gi]
   score={a:np.mean([metrics(y,np.array(r["probabilities"][a+"_"+mode]),weight)["macro_f1"] for r in runs]) for a in ARMS}
   for a in diffs:diffs[a].append(float(score["structured"]-score[a]))
  summary[mode]=dict(arms=arms,structured_minus={a:dict(point=arms["structured"]["mean_macro_f1"]-arms[a]["mean_macro_f1"],low=float(np.quantile(v,.025)),high=float(np.quantile(v,.975))) for a,v in diffs.items()},
                    interval="Paired movie-cluster percentile bootstrap, 2000 replicates, mean over three seeds; reused evaluation, not independent new accuracy evidence.")
 # Reload delivered models and independently reproduce all matched probabilities.
 samples,meta=load_data();reloads=[]
 for r in runs:
  for a in ARMS:
   model=Model(r["seed"],a=="structured",meta["morphemes"])
   with np.load(BASE/"models"/f"{a}-{r['seed']}.npz") as z:
    assert set(z.files)==set(model.p)
    for k in model.p:model.p[k][...]=z[k]
   p,_=predict(model,samples[a],list(range(1600,2000)));expected=np.array(r["probabilities"][a+"_matched"]);error=float(np.max(np.abs(p-expected)));assert error<1e-12,error
   reloads.append(dict(seed=r["seed"],arm=a,max_probability_difference=error))
 write(BASE/"results/classification-summary.json",dict(status="PASS",conditions=summary,reloaded_models=reloads,train=1600,evaluation=400,seeds=SEEDS,films=len(films),new_independent_accuracy_claim=False,closed_test_used=False,not_an_autoregressive_language_model=True))
 print(json.dumps(summary,indent=2),flush=True)
if __name__=="__main__":run()
