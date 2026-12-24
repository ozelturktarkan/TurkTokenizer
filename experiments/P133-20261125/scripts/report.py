"""Seen-development paired factorial report; model execution is never performed here."""
from common import *
from shape import ARMS
import collections,itertools
ALL=(*ARMS,"D");CATS=("owner_present","owner_absent","subject")
CONTRASTS={"F-T":{"F":1,"T":-1},"SF-S":{"SF":1,"S":-1},"S-T":{"S":1,"T":-1},"SF-F":{"SF":1,"F":-1},
 "field_main":{"F":.5,"T":-.5,"SF":.5,"S":-.5},"removal_main":{"S":.5,"T":-.5,"SF":.5,"F":-.5},
 "interaction":{"SF":1,"S":-1,"F":-1,"T":1}}
PAIRS=tuple(dict.fromkeys([(a,b) for a in ("N","T") for b in ARMS if a!=b]+[("S","SF"),("F","SF"),("T","D")]))
def totals(rr,a):
 n=len(rr);c=sum(r["predictions"][a]==r["target"] for r in rr);u=sum(r["predictions"][a] is None for r in rr)
 return dict(n=n,correct=c,wrong=n-c-u,abstain=u,failures=n-c,accuracy=c/n if n else None,coverage=(n-u)/n if n else None)
def change(r,a,b):
 x,y=r["predictions"][a],r["predictions"][b];g=r["target"]
 return "fixed" if x!=g and y==g else "broken" if x==g and y!=g else "wrong_to_other_wrong" if x!=g and y!=g and x!=y else "unchanged"
def effects(rr):
 return {name:sum(sum(w*(r["predictions"][a]==r["target"]) for a,w in weights.items()) for r in rr)/len(rr) for name,weights in CONTRASTS.items()}
def bootstrap(rr,repeats=10000,seed=13320261126):
 import numpy as np
 rng=np.random.default_rng(seed);samples=np.zeros((repeats,len(CONTRASTS)))
 for source in sorted({r["split"] for r in rr}):
  ss=[r for r in rr if r["split"]==source];groups=collections.defaultdict(list)
  for r in ss:groups[r["family_id"]].append(r)
  assert {len(v) for v in groups.values()}=={8}
  means=np.array([list(effects(groups[k]).values()) for k in sorted(groups)])
  samples+=means[rng.integers(0,len(groups),size=(repeats,len(groups)))].mean(axis=1)*len(ss)/len(rr)
 estimates=effects(rr);intervals=np.quantile(samples,[.025,.975],axis=0)
 return {name:dict(delta=estimates[name],ci95=intervals[:,i].tolist()) for i,name in enumerate(CONTRASTS)}
def group_summary(rr):
 families=collections.defaultdict(list);orderpairs=collections.defaultdict(list)
 for r in rr:
  families[r["family_id"]].append(r)
  orderpairs[(r["family_id"],r["role"],r["owner_present"])].append(r)
 assert all(len(v)==2 and {r["order"] for r in v}=={"A","B"} for v in orderpairs.values())
 diagnostics={}
 for a in ALL:
  answered=[r for r in rr if r["predictions"][a] is not None]
  dvalid=[r for r in rr if r["predictions"]["D"] is not None and r["predictions"][a] is not None]
  def is_absent(r):return r["choices"][r["predictions"][a]]=="Belirtilmedi"
  diagnostics[a]=dict(false_absence_owner=sum(r["category"]=="owner_present" and is_absent(r) for r in answered),
   false_absence_subject=sum(r["category"]=="subject" and is_absent(r) for r in answered),
   person_under_owner_absence=sum(r["category"]=="owner_absent" and not is_absent(r) for r in answered),
   D_disagreement=sum(r["predictions"][a]!=r["predictions"]["D"] for r in dvalid),D_disagreement_denominator=len(dvalid),
   correct_given_correct_field=sum(r["field_correct"] and r["predictions"][a]==r["target"] for r in rr),
   field_conditional_denominator=sum(r["field_correct"] for r in rr))
 return dict(all={a:totals(rr,a) for a in ALL},
  categories={c:{a:totals([r for r in rr if r["category"]==c],a) for a in ALL} for c in CATS},
  effects=effects(rr),changes={b+"-"+a:dict(collections.Counter(change(r,a,b) for r in rr)) for a,b in PAIRS},
  whole_family_correct={a:sum(all(r["predictions"][a]==r["target"] for r in g) for g in families.values()) for a in ALL},
  order_consistent={a:sum(g[0]["predictions"][a]==g[1]["predictions"][a] for g in orderpairs.values()) for a in ALL},
  order_pair_denominator=len(orderpairs),diagnostics=diagnostics)
def summarize(rr,technical_ok,with_bootstrap=True):
 assert len(rr)==288 and len({r["id"] for r in rr})==288
 result={}
 for cohort,n in (("stress",160),("controls",128)):
  subset=[r for r in rr if r["cohort"]==cohort];assert len(subset)==n
  result[cohort]=group_summary(subset)
  result[cohort]["sources"]={s:group_summary([r for r in subset if r["split"]==s]) for s in ("new_assessment","old_regression")}
  if with_bootstrap:result[cohort]["bootstrap"]=bootstrap(subset)
 eligible=[a for a in ("F","S","SF") if technical_ok and all(result[co]["categories"][cat][a]["failures"]<=result[co]["categories"][cat]["N"]["failures"] for co in result for cat in CATS)]
 ranked=sorted(eligible,key=lambda a:(-result["stress"]["all"][a]["correct"],-result["controls"]["all"][a]["correct"],("F","S","SF").index(a)))
 return dict(cohorts=result,combined_descriptive_only=group_summary(rr),
  decision=dict(technical_ok=technical_ok,eligible=eligible,selected=ranked[0] if ranked else None,independent_acceptance=False),
  bootstrap=dict(repeats=10000,seed=13320261126,strata="cohort x original source",interpretation="descriptive seen-family sensitivity"),
  caveats=["Seen error families and prior-success controls; no independent performance claim.","Agent synthetic draft references, not human gold.",
   "Operational interventions also change tokens/positions; not pure semantic causality.","P21 and old acceptance rules unchanged."])
def archive_check(preds,archive):
 actual={(r["id"],r["arm"]):r for r in preds if r["phase"]=="main" and r["arm"] in ("N","T")}
 assert len(actual)==576 and len(archive)==576
 differences=[dict(id=x["id"],arm=x["arm"],fields=[k for k in ("prediction","probabilities","logits","shape") if actual[x["id"],x["arm"]][k]!=x[k]]) for x in archive]
 differences=[d for d in differences if d["fields"]]
 return dict(status="FAIL" if differences else "PASS",comparisons=576,differences=differences)
def write_report():
 verify_ready();tech=read(BASE/"results/technical.json")
 preds=rows(BASE/"results/predictions.jsonl");assert len(preds)==1600
 main={(r["id"],r["arm"]):r for r in preds if r["phase"]=="main"};assert len(main)==1440
 refs=rows(BASE/"data/reference/main.jsonl");inputs={r["id"]:r for r in rows(BASE/"data/inputs/main.jsonl")}
 publics={r["id"]:r for r in rows(BASE/"data/public/main.jsonl")}
 diag={r["id"]:r for r in rows(BASE/"data/reference/prior-diagnostics.jsonl")}
 records=[]
 for ref in refs:
  rid=ref["id"];x=inputs[rid];p=publics[rid]
  records.append({**ref,**diag[rid],**p,
   "predictions":{a:main[rid,a]["prediction"] for a in ARMS}|{"D":x["D"]["prediction"]},
   "query":x["query"],"routing":x["routing"],"D":x["D"],"field_line":x["field_line"],"cropping_applied":x["cropping_applied"],
   "active_tokens":{a:len(v) for a,v in x["ids"].items()},
   "seconds":{a:main[rid,a]["seconds"] for a in ARMS},
   "logits":{a:main[rid,a]["logits"] for a in ARMS},"probabilities":{a:main[rid,a]["probabilities"] for a in ARMS},
   "top_logit_ties":{a:[i for i,v in enumerate(main[rid,a]["logits"]) if v==max(main[rid,a]["logits"])] for a in ARMS}})
 result=summarize(records,tech["status"]=="PASS")
 focus=read(BASE/"data/reference/focus.json")
 result["focus"]={name:[r["id"] for r in records if r["id"] in ids] for name,ids in focus.items()}
 result["focus"]["prior_owner_9"]=[r["id"] for r in records if r["id"] in focus["prior_33"] and r["category"]=="owner_present"]
 assert len(result["focus"]["prior_33"])==33 and len(result["focus"]["prior_owner_9"])==9
 result["technical"]=tech
 changes=[dict(id=r["id"],baseline=a,arm=b,change=change(r,a,b),before=r["predictions"][a],after=r["predictions"][b],target=r["target"]) for r in records for a,b in PAIRS if change(r,a,b)!="unchanged"]
 jsonl(BASE/"results/all-288-questions.jsonl",records);jsonl(BASE/"results/changes.jsonl",changes)
 save(BASE/"results/summary.json",result)
 lines=["P133 — Görülmüş geliştirme pilotu","Teknik durum: "+tech["status"],"Aday: "+str(result["decision"]["selected"])]
 for co,x in result["cohorts"].items():
  lines+=[co+": "+json.dumps(x["all"],ensure_ascii=False),"Etkiler: "+json.dumps(x["bootstrap"],ensure_ascii=False)]
 lines+=result["caveats"]
 (BASE/"results/SONUC.txt").write_text("\n".join(lines)+"\n",encoding="utf8")
def check_report():
 rr=[]
 for co,counts in (("stress",(11,9)),("controls",(8,8))):
  for source,n in zip(("new_assessment","old_regression"),counts):
   for f in range(n):
    for presence,order,role in itertools.product((True,False),("A","B"),("owner","subject")):
     rid=f"{co}:{source}:{f}:{presence}:{order}:{role}"
     rr.append(dict(id=rid,family_id=f"{co}:{source}:{f}",split=source,cohort=co,role=role,order=order,owner_present=presence,
      category="subject" if role=="subject" else "owner_present" if presence else "owner_absent",
      target=0,choices=["x","y","z","Belirtilmedi"],field_correct=True,predictions=dict(N=1,T=1,F=0,S=1,SF=0,D=None)))
 s=summarize(rr,True)
 for co in ("stress","controls"):
  b=s["cohorts"][co]["bootstrap"]
  assert b["field_main"]["ci95"]==[1.,1.] and b["removal_main"]["ci95"]==[0.,0.] and b["interaction"]["ci95"]==[0.,0.]
 assert s["decision"]["selected"]=="F" and s["combined_descriptive_only"]["all"]["D"]["abstain"]==288
 assert summarize(rr,False,False)["decision"]["selected"] is None
 # One category loss in either cohort blocks an otherwise better candidate.
 for r in rr:r["predictions"].update(N=0,F=0,S=0,SF=0)
 rr[0]["predictions"]["F"]=1
 s=summarize(rr,True,False);assert "F" not in s["decision"]["eligible"] and s["decision"]["selected"]=="S"
 for r in rr:r["predictions"].update(F=1,S=1,SF=1)
 assert summarize(rr,True,False)["decision"]["selected"] is None
 assert change(rr[0],"N","F")=="broken"
 for r in rr:r["predictions"].update(T=1,F=1,S=1,SF=0)
 assert effects(rr)["interaction"]==1
 # Mixed family bootstrap must have a nondegenerate interval.
 for r in rr:r["predictions"]["F"]=int(r["family_id"].split(":")[-1])%2
 b=bootstrap([r for r in rr if r["cohort"]=="stress"])
 assert b["F-T"]["ci95"][0]<b["F-T"]["delta"]<b["F-T"]["ci95"][1]
 return dict(status="PASS",synthetic_only=True,model_predictions=0,paired_family_bootstrap=True,
  factorial_algebra=True,abstentions_in_denominator=True,category_guards_both_cohorts=True,technical_failure_blocks_selection=True)
