from common import *
import collections,statistics
import numpy as np
CATEGORIES=("owner_present","owner_absent","subject")
def metrics(pp):
 out={cat:float(np.mean([p["correct"] for p in pp if p["category"]==cat])) for cat in CATEGORIES}
 out["macro"]=float(np.mean(list(out.values())))
 out["overall"]=float(np.mean([p["correct"] for p in pp]))
 out["owner_false_person"]=1-out["owner_absent"]
 out["nll"]=float(np.mean([p.get("nll",0) for p in pp]))
 out["errors"]={cat:sum(not p["correct"] for p in pp if p["category"]==cat) for cat in CATEGORIES}
 return out
def compare(runs,control,category=None):
 index={a:{p["id"]:p for p in rr} for a,rr in runs.items()}
 assert set(index["N"])==set(index[control])
 groups=collections.defaultdict(list)
 for ident,p in index["N"].items():groups[p["family_id"]].append(ident)
 diffs=[]
 for family in sorted(groups):
  vv=[]
  for cat in ((category,) if category else CATEGORIES):
   ids=[i for i in groups[family] if index["N"][i]["category"]==cat];assert ids
   vv.append(np.mean([int(index["N"][i]["correct"])-int(index[control][i]["correct"]) for i in ids]))
  diffs.append(float(np.mean(vv)))
 values=np.array(diffs);rng=np.random.default_rng(13120261126)
 samples=np.concatenate([values[rng.integers(0,len(values),size=(100,len(values)))].mean(1) for _ in range(100)])
 ci=np.quantile(samples,[.0125,.9875]).tolist()
 wanted=[i for i,p in index["N"].items() if category is None or p["category"]==category]
 return dict(delta=float(values.mean()),ci=ci,confidence_level=.975,clusters=len(values),
  fixed=sum(not index[control][i]["correct"] and index["N"][i]["correct"] for i in wanted),
  broken=sum(index[control][i]["correct"] and not index["N"][i]["correct"] for i in wanted))
def decision(mm,cmp):
 rules=dict(absence_gain=cmp["N-E_absent"]["delta"]>=.05 and cmp["N-E_absent"]["ci"][0]>0,
  binding_gain=cmp["N-X_macro"]["delta"]>=.05 and cmp["N-X_macro"]["ci"][0]>0,
  plain_gain=mm["N"]["macro"]-mm["P"]["macro"]>=.05,
  explicit_owner_guard=mm["N"]["owner_present"]>=max(mm["P"]["owner_present"],mm["E"]["owner_present"])-.02-1e-12,
  subject_guard=mm["N"]["subject"]>=mm["P"]["subject"]-.02-1e-12)
 return dict(rules=rules,advance_signal=all(rules.values()),plain_ceiling_limited=mm["P"]["macro"]>.95,
             single_seed_exploratory=True,automatic_followup=False)
def pair_metrics(pp):
 byfamily=collections.defaultdict(list)
 for p in pp:byfamily[p["family_id"]].append(p)
 cf=[];order=collections.defaultdict(list);agreement=collections.defaultdict(list);same_wrong=collections.defaultdict(list)
 for ff in byfamily.values():
  for o in ("A","B"):
   pair=[p for p in ff if p["role"]=="owner" and p["order"]==o];assert len(pair)==2
   cf.append(all(p["correct"] for p in pair))
  for role in ("owner","subject"):
   for present in (True,False):
    pair=[p for p in ff if p["role"]==role and p["owner_present"]==present];assert len(pair)==2
    order[role].append(all(p["correct"] for p in pair))
    same=pair[0]["prediction"]==pair[1]["prediction"];agreement[role].append(same)
    same_wrong[role].append(same and not any(p["correct"] for p in pair))
 return dict(owner_counterfactual=dict(pairs=len(cf),joint_correct=float(np.mean(cf))),
  order={r:dict(pairs=len(v),joint_correct=float(np.mean(v)),same_answer=float(np.mean(agreement[r])),
    same_wrong_answer=float(np.mean(same_wrong[r]))) for r,v in order.items()})
def main():
 from worker import complete_train
 assert all(complete_train(a) for a in ARMS)
 verify_data();wanted={r["id"]:r for r in rows("assessment")};runs={};trains={};evals={}
 for a in ARMS:
  t=read(BASE/f"results/train-{a}.json");e=read(BASE/f"results/eval-{a}.json");trains[a]=t;evals[a]=e
  assert e["status"]=="COMPLETE" and e["identity"]==identity()
  assert e["checkpoint_sha256"]==sha(BASE/f"models/{a}.pt")
  pp=e["predictions"];assert len(pp)==len({p["id"] for p in pp})==512 and {p["id"] for p in pp}==set(wanted)
  for p in pp:
   r=wanted[p["id"]]
   assert all(p[k]==r[k] for k in ("family_id","role","category","order","owner_present","target"))
   assert p["correct"]==(p["prediction"]==p["target"])
   assert len(p["probabilities"])==4 and np.isfinite(p["probabilities"]).all()
   assert all(0<=x<=1 for x in p["probabilities"]) and abs(sum(p["probabilities"])-1)<1e-5
   assert np.isfinite(p["nll"]) and p["nll"]>=0
   assert p["prediction"]==int(np.argmax(p["probabilities"]))
  runs[a]=pp
 for key in ("identity","initial_sha256","frozen_sha256","order_sha256","steps","examples","parameters"):
  assert len({digest(t[key]) for t in trains.values()})==1,key
 assert all(t["frozen_unchanged"] and not t["evaluation_seen"] for t in trains.values())
 mm={a:metrics(pp) for a,pp in runs.items()}
 cmp={"N-E_absent":compare(runs,"E","owner_absent"),"N-X_macro":compare(runs,"X")}
 costs={}
 for a,e in evals.items():
  lat=e["microbatch_seconds"];stage=[p["recorded_preparation_seconds"]+p["model_batch_seconds_per_row"] for p in e["predictions"]]
  costs[a]=dict(train_seconds=trains[a]["training_seconds"],eval_seconds=e["seconds"],
    mean_active_tokens=float(np.mean([p["active_tokens"] for p in e["predictions"]])),
    microbatch_median_seconds=float(np.median(lat)),microbatch_p95_seconds=float(np.quantile(lat,.95)),
    accounted_stage_median_seconds=float(np.median(stage)),accounted_stage_p95_seconds=float(np.quantile(stage,.95)),
    peak_cuda_bytes=max(trains[a]["peak_cuda_allocated"],e["peak_cuda_allocated"]),
    latency_scope="Recorded preparation (with its cache state) + per-row share of measured microbatch. Not a synchronous fresh-native single-request latency benchmark.")
 result=dict(status="COMPLETE",stage="P131",identity=identity(),metrics=mm,comparisons=cmp,decision=decision(mm,cmp),
  pairs={a:pair_metrics(pp) for a,pp in runs.items()},costs=costs,data_scope="Agent-authored synthetic development pilot",
  native_coverage=read(BASE/"data/manifest.json")["native_statuses"],closed_test_accessed=False,
  fixed_seed=13111,training_runs=4,total_optimizer_steps=384,automatic_followup=False)
 save(BASE/"summary.json",result)
 text=["P131 — SONUÇ","Tek seed'e koşullu sentetik geliştirme pilotu; bağımsız Türkçe başarısı değildir.","",
       "Kol | Açık sahip | Sahip belirtilmemiş | Özne | Makro"]
 for a,m in mm.items():text.append(a+" | "+" | ".join(f"%{100*m[k]:.3f}" for k in (*CATEGORIES,"macro")))
 for name,c in cmp.items():text.append(f"{name}: {c['delta']*100:+.3f} puan; %97,5 aralık [{c['ci'][0]*100:+.3f}, {c['ci'][1]*100:+.3f}]")
 text.append("İlerleme sinyali: "+str(result["decision"]["advance_signal"]))
 text.append("Kural ayrıntıları, belirsizlik, çift ölçümleri ve maliyet kapsamı summary.json içindedir.")
 (BASE/"SONUC.txt").write_text("\n".join(text)+"\n",encoding="utf8")
 files=[BASE/"summary.json",BASE/"SONUC.txt",BASE/"preparation-receipt.json"]
 files += [p for folder in ("results","models") for p in (BASE/folder).iterdir() if p.is_file()]
 save(BASE/"release-receipt.json",dict(status="COMPLETE",engineering="PASS",identity=identity(),
      files_sha256={p.relative_to(BASE).as_posix():sha(p) for p in files}))
if __name__=="__main__":main()
