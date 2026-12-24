"""Finite schedule, pure CPU and label-free. Mock execution is not model inference."""
from common import *
from shape import ARMS
def schedule(dev,main,sentinel_ids):
 assert len(dev)==16 and len(main)==288 and len(sentinel_ids)==16
 lookup={r["id"]:r for r in dev}
 assert len(lookup)==16 and len({r["id"] for r in main})==288
 assert len(set(sentinel_ids))==16 and all(x in lookup for x in sentinel_ids)
 result=[]
 for phase,rr in (("sentinel_start",[lookup[x] for x in sentinel_ids]),("main",main),("sentinel_end",[lookup[x] for x in sentinel_ids])):
  for r in rr:
   assert set(r["ids"])==set(ARMS)
   for arm in ARMS:
    x=r["ids"][arm];assert 0<len(x)<=512
    result.append(dict(phase=phase,id=r["id"],arm=arm,token_ids=x))
 assert len(result)==1600
 return result
def execute(plan,backend,emit,should_stop):
 for index,item in enumerate(plan):
  if should_stop():raise InterruptedError("STOP requested; partial outputs retained; no automatic restart")
  # Only token IDs go into a backend. IDs/arm/phase are bookkeeping.
  pred=backend(item["token_ids"])
  assert pred["prediction"] in range(4) and len(pred["probabilities"])==4
  assert all(0<=v<=1 for v in pred["probabilities"]) and abs(sum(pred["probabilities"])-1)<1e-5
  emit(dict(index=index,phase=item["phase"],id=item["id"],arm=item["arm"],**pred))
def sentinel_check(predictions):
 a={(x["id"],x["arm"]):x for x in predictions if x["phase"]=="sentinel_start"}
 b={(x["id"],x["arm"]):x for x in predictions if x["phase"]=="sentinel_end"}
 assert len(a)==len(b)==80 and a.keys()==b.keys()
 differences=[list(k) for k in a if any(a[k][field]!=b[k][field] for field in ("prediction","probabilities","logits","shape"))]
 return dict(status="PASS" if not differences else "FAIL",pairs=80,differences=differences,exact_probabilities_required=True)
