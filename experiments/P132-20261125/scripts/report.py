"""CPU-only report. Real scoring requires all 2400 authorized predictions."""
from common import *
import collections
ARMS=("N","R","T","D")
def totals(records,arm):
 n=len(records);correct=sum(r["predictions"][arm]==r["target"] for r in records)
 abstain=sum(r["predictions"][arm] is None for r in records)
 return dict(n=n,correct=correct,wrong=n-correct-abstain,abstain=abstain,failures=n-correct,
             accuracy=correct/n if n else None,coverage=(n-abstain)/n if n else None)
def comparison(records,a,b):
 change=collections.Counter()
 for r in records:
  x,y=r["predictions"][a],r["predictions"][b];gold=r["target"]
  tag="fixed" if x!=gold and y==gold else "broken" if x==gold and y!=gold else "wrong_to_other_wrong" if x!=gold and y!=gold and x!=y else "unchanged_correctness"
  change[tag]+=1
 return dict(change)
def bootstrap(records,repeats=10000,seed=13220261126):
 import numpy as np
 groups=collections.defaultdict(list)
 for r in records:groups[r["family_id"]].append(int(r["predictions"]["T"]==r["target"])-int(r["predictions"]["N"]==r["target"]))
 assert len(groups)==32 and {len(v) for v in groups.values()}=={8}
 means=np.array([sum(groups[k])/len(groups[k]) for k in sorted(groups)],dtype=np.float64)
 rng=np.random.default_rng(seed);sample=means[rng.integers(0,32,size=(repeats,32))].mean(axis=1)
 return dict(contrast="T-N",delta_accuracy=float(means.mean()),ci95=[float(x) for x in np.quantile(sample,[.025,.975])],
  family_count=32,repeats=repeats,seed=seed,method="paired family means, numpy default_rng PCG64, percentile linear")
def summarize(records,technical_ok):
 result={}
 for split in ("new_assessment","old_regression"):
  rr=[r for r in records if r["split"]==split];n=256 if split=="new_assessment" else 512;assert len(rr)==n
  fam=collections.defaultdict(list)
  for r in rr:fam[r["family_id"]].append(r)
  result[split]=dict(all={a:totals(rr,a) for a in ARMS},
   categories={cat:{a:totals([r for r in rr if r["category"]==cat],a) for a in ARMS} for cat in ("owner_present","owner_absent","subject")},
   changes={b+"-"+a:comparison(rr,a,b) for a,b in (("N","R"),("R","T"),("N","T"),("T","D"))},
   family_joint_correct={a:sum(all(r["predictions"][a]==r["target"] for r in group) for group in fam.values()) for a in ARMS},
   failures_by_stage=dict(collections.Counter(r.get("failure_stage","NOT_CLASSIFIED") for r in rr)),
   diagnostics=dict(query_role_correct=sum(r.get("query_role_correct",False) for r in rr),
    unique_correct_event=sum(r.get("unique_correct_event",False) for r in rr),
    field_correct_given_correct_event=sum(r.get("field_correct",False) and r.get("unique_correct_event",False) for r in rr),
    field_conditional_denominator=sum(r.get("unique_correct_event",False) for r in rr),
    option_correct_given_correct_field=sum(r["predictions"]["D"]==r["target"] and r.get("field_correct",False) for r in rr),
    option_conditional_denominator=sum(r.get("field_correct",False) for r in rr)))
 primary=bootstrap([r for r in records if r["split"]=="new_assessment"])
 cats=result["new_assessment"]["categories"]
 no_regression=all(v["T"]["failures"]<=v["N"]["failures"] for v in cats.values())
 primary.update(technical_ok=technical_ok,no_category_regression=no_regression,
  limited_followup_signal=technical_ok and primary["delta_accuracy"]>0 and primary["ci95"][0]>0 and no_regression)
 return dict(splits=result,primary=primary,not_general_Turkish_or_P21_accuracy=True,
  caveats=["Synthetic agent draft references, not independent human gold.",
   "R/T alter format and active length; semantic causality is not isolated.",
   "Fixed geometry does not establish the cause of earlier padding sensitivity.",
   "Old regression and DEV are seen development data. No closed TEST accessed.",
   "Conditional diagnostic denominators do not replace end-to-end denominators."])
def diagnostic(ref,row,context,event):
 from matcher import WORDS
 expected_role="SUBJECT" if ref["role"]=="subject" else "OVERT_OWNER"
 sid="C"+str(ref["target_event_reference_only"]+1)
 qr=row["query"]["requested_role"]==expected_role
 er=row["routing"]["routing_state"]=="UNIQUE" and row["routing"]["selected_event_id"]==sid
 field=row["D"]["field"];expected_person=event[ref["role"]]
 if expected_person is None:
  fr=field["state"]=="EXPLICIT_ABSENCE" and field.get("event_id")==sid
 else:
  indexes=[i for i,x in enumerate(event["word_identity"]) if x==expected_person]
  assert len(indexes)==1
  m=list(WORDS.finditer(event["text"]))[indexes[0]]
  fr=field["state"]=="SOURCE_FIELD" and field["source"]==dict(sentence_id=sid,start=m.start(),end=m.end())
 inventory=[]
 target=context["view"][ref["target_event_reference_only"]]
 for name,truth in (("predicate",event["verb"]),("subject",event["subject"]),("object",event["object"]),("owner",event["owner"])):
  if truth is None:continue
  av=target["anchors"].get(name,{})
  raw_roots={json.loads(k)[0] for k in av.get("original_keys",[])}
  accepted_roots={x[0] for x in av.get("lexical_identities",[])}
  if truth not in raw_roots:inventory.append(dict(field=name,type="NATIVE_REFERENCE_ROOT_NOT_FOUND",reference_root=truth))
  elif truth not in accepted_roots:inventory.append(dict(field=name,type="OUTSIDE_CONSUMER_G0_SCOPE",reference_root=truth))
 if inventory:stage="native_inventory_or_consumer_scope"
 elif not all(c["complete"] for c in context["view"]):stage="upstream_analysis_unknown"
 elif not qr:stage="question_role"
 elif not er:stage="event_"+row["routing"]["routing_state"].lower()
 elif not fr:stage="source_field"
 elif row["D"]["prediction"]!=ref["target"]:stage="option_"+row["D"]["state"].lower()
 else:stage="none"
 return dict(query_role_correct=qr,unique_correct_event=er,field_correct=fr,failure_stage=stage,inventory_diagnostics=inventory)
def focus():
 p=EXP/"P131-SORU-INCELEMESI-20261125/soru-incelemesi.json"
 assert sha(p)=="5863ae7de47c6e0d1f2682a735cbb2de48a4adb7fb07106b5d62038b5bbfb70f"
 cases=read(p)["cases"];twenty={r["id"] for r in cases}
 nine={r["id"] for r in cases if r["direction"]=="broken" and r["category"]=="subject"}
 assert len(twenty)==20 and len(nine)==9;return twenty,nine
def write_report():
 verify_ready();tech=read(BASE/"results/technical.json")
 preds=rows(BASE/"results/predictions.jsonl");assert len(preds)==2400
 main={(r["id"],r["arm"]):r for r in preds if r["phase"]=="main"};assert len(main)==2304
 refs=rows(BASE/"data/reference/new_assessment.jsonl")+rows(BASE/"data/reference/old_regression.jsonl")
 inputs={r["id"]:r for split in ("new_assessment","old_regression") for r in rows(BASE/f"data/inputs/{split}.jsonl")}
 publics={r["id"]:r for split in ("new_assessment","old_regression") for r in rows(BASE/f"data/public/{split}.jsonl")}
 contexts={r["id"]:r for r in rows(BASE/"data/public/context-evidence.jsonl")}
 events={c["id"]:c for c in read(BASE/"data/reference/contexts-new.json")+read(OLD/"data/contexts.json")}
 records=[]
 for ref in refs:
  r=inputs[ref["id"]];p=publics[ref["id"]];c=contexts[p["context_id"]]
  prediction={a:main[ref["id"],a]["prediction"] for a in ("N","R","T")}|{"D":r["D"]["prediction"]}
  event=events[p["context_id"]]["events"][ref["target_event_reference_only"]]
  diag=diagnostic(ref,r,c,event)
  records.append({**ref,**diag,"predictions":prediction,"question":p["question"],"context":p["context"],"choices":p["choices"],
   "query":r["query"],"routing":r["routing"],"D":r["D"],
   "active_tokens":{a:len(x) for a,x in r["ids"].items()},
   "latency_seconds":{a:main[ref["id"],a]["seconds"] for a in ("N","R","T")},
   "route_seconds":r["route_seconds"],"preparation_seconds":r["preparation_seconds"]})
 result=summarize(records,tech["status"]=="PASS");twenty,nine=focus()
 result["prior_focus"]={name:{"n":len(ids),"rows":[r for r in records if r["id"] in ids],
  "changes":{b+"-"+a:comparison([r for r in records if r["id"] in ids],a,b) for a,b in (("N","R"),("N","T"),("T","D"))}}
  for name,ids in (("prior_20",twenty),("prior_9_subject_regressions",nine))}
 result["technical"]=tech
 jsonl(BASE/"results/all-768-questions.jsonl",records);save(BASE/"results/summary.json",result)
 lines=["P132 — N/R/T/D sonuçları","Referans: ajan tasarımı sentetik taslak; insan gold değildir.",
        "Teknik sözleşme: "+tech["status"],"Birincil T-N: "+json.dumps(result["primary"],ensure_ascii=False)]
 for split,x in result["splits"].items():
  lines.append(split+": "+json.dumps(x["all"],ensure_ascii=False))
 lines.extend(result["caveats"])
 (BASE/"results/SONUC.txt").write_text("\n".join(lines)+"\n",encoding="utf8")
def check_report():
 # Synthetic predictions test denominators/bootstrap/decision; never score actual new assessment.
 rr=[]
 for split,nf in (("new_assessment",32),("old_regression",64)):
  for f in range(nf):
   for i in range(8):
    rr.append(dict(id=f"{split}:{f}:{i}",split=split,family_id=f"{split}:{f}",category="owner_present" if i<2 else "owner_absent" if i<4 else "subject",
     target=0,predictions=dict(N=1,R=1,T=0,D=None)))
 s=summarize(rr,True);assert s["primary"]["ci95"]==[1.,1.] and s["primary"]["limited_followup_signal"]
 assert s["splits"]["new_assessment"]["all"]["D"]==dict(n=256,correct=0,wrong=0,abstain=256,failures=256,accuracy=0.,coverage=0.)
 assert comparison(rr,"N","T")=={"fixed":768}
 for r in rr:r["predictions"]["T"]=1
 s=summarize(rr,True);assert s["primary"]["ci95"]==[0.,0.] and not s["primary"]["limited_followup_signal"]
 for r in rr:r["predictions"].update(N=0,T=1)
 s=summarize(rr,True);assert s["primary"]["ci95"]==[-1.,-1.] and not s["primary"]["limited_followup_signal"]
 # Mixed paired families and deterministic repeat.
 for j,r in enumerate(rr):r["predictions"]["T"]=0 if (j//8)%2==0 else 1
 x=[r for r in rr if r["split"]=="new_assessment"];a=bootstrap(x);assert a==bootstrap(x) and a["ci95"][0]<a["delta_accuracy"]<a["ci95"][1]
 twenty,nine=focus()
 return dict(status="PASS",synthetic_only=True,bootstrap_repeats=10000,seed=13220261126,
             abstentions_in_denominator=True,focus_counts=[len(twenty),len(nine)],actual_new_assessment_scored=False)
