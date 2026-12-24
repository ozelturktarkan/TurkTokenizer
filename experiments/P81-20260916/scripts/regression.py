import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p81_common import *
from client import Client,first_difference
from p60_support import object_digest
label=sys.argv[1];scope=sys.argv[2] if len(sys.argv)>2 else "pilot"
docs=read(BASE/"fixtures/corpus.json");refs=read(BASE/"fixtures/reference-results.json")
if scope=="pilot":docs=docs[:12]
elif scope=="panels":docs=docs[:84]
elif scope!="all":raise ValueError(scope)
path=BASE/"results"/f"regression-{label}-{scope}.jsonl"
c=Client(label);started=time.perf_counter();samples=[];occurrences=0
try:
 with path.open("x",encoding="utf8") as out:
  for i,d in enumerate(docs,1):
   response=c.request(dict(op="analyze",text=d["text"],audit=True));assert response.get("ok"),response
   result=response["result"];assert result["input_ids"]==d["expected"],("IDs",d["id"])
   actual=object_digest(result)
   if actual!=refs[d["id"]]["result_sha256"]:
    write(BASE/"results"/f"failure-{label}-{scope}.json",dict(id=d["id"],result=result,actual=actual,expected=refs[d["id"]]));raise AssertionError(("result",d["id"]))
   assert c.call("decode",ids=result["input_ids"])==d["text"]
   assert c.call("encode",text=d["text"])==result["input_ids"],("ID-only API",d["id"])
   traces=[]
   for row in response["audit"]:
    scores={key:tuple(values) for key,values in row["scores"].items()}
    traces.append(dict(raw=row["raw"],candidates=object_digest(row["candidates"]),scores=object_digest(scores),decision=object_digest(row["decision"])))
   trace_digest=object_digest(traces)
   if trace_digest!=refs[d["id"]]["candidate_scores_sha256"]:
    write(BASE/"results"/f"trace-failure-{label}-{scope}.json",dict(id=d["id"],audit=response["audit"],trace=traces,actual=trace_digest,expected=refs[d["id"]]));raise AssertionError(("candidate/score trace",d["id"]))
   occurrences+=len(traces)
   out.write(json.dumps(dict(id=d["id"],result_sha256=actual,candidate_scores_sha256=trace_digest,occurrences=len(traces),ids_equal=True,utf8_equal=True))+"\n");out.flush()
   if i%25==0 or i==len(docs):
    info=c.call("info");samples.append(dict(documents=i,info=info));print("RUST REGRESSION",label,scope,i,"/",len(docs),"sec",round(time.perf_counter()-started,1),"MiB",round(info["memory"]["working_set_bytes"]/2**20,3),flush=True)
 write(BASE/"results"/f"regression-{label}-{scope}-summary.json",dict(status="PASS",documents=len(docs),occurrences=occurrences,seconds_with_verification=time.perf_counter()-started,samples=samples,binary_sha256=sha(BASE/"bin"/f"turktokenizer-{label}.exe"),full_result_candidate_score_decision_ids_utf8_equal=True,not_a_speed_benchmark=True,closed_test_used=False))
finally:c.close()
