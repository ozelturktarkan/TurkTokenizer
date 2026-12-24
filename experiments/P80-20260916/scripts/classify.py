import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
from classifier_math import *
def classify():
 verify();train=read(BASE/"data/task-train.json");evaluation=read(BASE/"data/task-eval.json");cache=read(BASE/"data/verified-task-ids.json")
 ids=[r["id"] for r in train+evaluation];assert len(set(ids))==2000
 assert not ({r["movie"] for r in train}&{r["movie"] for r in evaluation})
 labels=np.array([r["label"] for r in train],dtype=float);gold=np.array([r["label"] for r in evaluation],dtype=int)
 results={};probs={};predictions={};reproduction=[]
 for arm in ["p78","bpe32k","fallback2304"]:
  for d in train+evaluation:assert hashlib.sha256(d["text"].encode()).hexdigest()==cache[arm][d["id"]]["text_sha256"]
  sequences=[cache[arm][rid]["ids"] for rid in ids];results[arm]=[];probs[arm]=[];predictions[arm]=[]
  oldarm="p21" if arm=="p78" else arm
  oldpred=read(P56/"task-predictions.json")["arms"][oldarm]
  for j,seed in enumerate(SEEDS):
   t=time.perf_counter();x=features(sequences,seed);feature_s=time.perf_counter()-t
   weights,bias,training=fit(x[:1600],labels)
   t=time.perf_counter();p=expit(x[1600:]@weights+bias);predict_s=time.perf_counter()-t
   scores=metrics(gold,p);probs[arm].append(p)
   results[arm].append(dict(seed=seed,metrics=scores,training=training,feature_seconds=feature_s,classification_seconds=predict_s))
   predictions[arm].append(dict(seed=seed,positive_probabilities=p.tolist()))
   np.savez_compressed(BASE/"classifiers"/f"{arm}-{seed}.npz",weights=weights,bias=bias)
   with np.load(P56/"classifiers"/f"{oldarm}-{seed}.npz") as previous:
    reproduction.append(dict(arm=arm,seed=seed,weights_bitwise_equal=np.array_equal(weights,previous["weights"]),bias_equal=bool(bias==previous["bias"]),
     max_probability_difference=float(np.max(np.abs(p-np.array(oldpred[j]["positive_probabilities"])))),predicted_labels_equal=bool(np.array_equal(p>=.5,np.array(oldpred[j]["positive_probabilities"])>=.5))))
   print("CLASSIFY",arm,seed,"F1",round(scores["macro_f1"],8),flush=True)
 means={a:{m:float(np.mean([r["metrics"][m] for r in v])) for m in ["macro_f1","accuracy","log_loss"]} for a,v in results.items()}
 # Original bootstrap implementation names its primary arm p21; preserve its exact math.
 boot=group_bootstrap(gold,[r["movie"] for r in evaluation],{"p21":probs["p78"],"bpe32k":probs["bpe32k"],"fallback2304":probs["fallback2304"]})
 write(BASE/"results/task-predictions-v1.json",dict(ids=[r["id"] for r in evaluation],labels=gold.tolist(),arms=predictions))
 write(BASE/"results/task-results-v1.json",dict(status="PASS",train=1600,evaluation=400,seeds=SEEDS,steps=STEPS,dimension=DIMENSION,learning_rate=LR,l2=L2,
  arms=results,means=means,paired_bootstrap=boot,reproduction=reproduction,
  tokenization_source="P56 ID cache whose exact equality for all 2000 reviews was verified by the unchanged P78 binary in its sealed 2084-document regression. Classifiers newly trained in P80; all 84 panel texts separately freshly encoded by P78.",
  same_previously_seen_evaluation=True,new_independent_accuracy_claim=False,closed_test_used=False,tokenizer_retrained=False,bpe_retrained=False))
 print("CLASSIFICATION PASS",means,flush=True)
if __name__=="__main__":classify()
