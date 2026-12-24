import sys,collections,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
from components import component
def validate(development=False):
 if not development:verify()
 refs=read(BASE/"data/reference-results.json");docs=read(BASE/"data/p55-inputs.json")
 if development:docs=docs[:2]
 rows=[];start=time.perf_counter()
 m=component("p78")
 from p60_support import object_digest
 try:
  for i,d in enumerate(docs,1):
   ids=m.encode(d["text"]);assert ids==d["p21_ids"] and m.decode(ids)==d["text"],d["id"]
   digest=object_digest(m.last);assert digest==refs[d["id"]]["result_sha256"],d["id"]
   rows.append(dict(id=d["id"],panel=d["panel"],p78=len(ids),result_sha256=digest,ids_equal=True,roundtrip=True))
   if i%10==0:print("P78 PANELS",i,"/",len(docs),flush=True)
  native=m.native_state()
 finally:m.close()
 native_final=m.native_final
 for arm in ["bpe32k","fallback2304"]:
  m=component(arm)
  try:
   for d,row in zip(docs,rows):
    ids=m.encode(d["text"]);assert m.decode(ids)==d["text"];row[arm]=len(ids)
  finally:m.close()
 totals={a:sum(r[a] for r in rows) for a in ["p78","bpe32k","fallback2304"]}
 if not development:assert totals==dict(p78=33173,bpe32k=18310,fallback2304=33970)
 panels={p:{a:sum(r[a] for r in rows if r["panel"]==p) for a in totals} for p in sorted({r["panel"] for r in rows})}
 write(BASE/("results/development-smoke.json" if development else "results/lengths-v1.json"),dict(status="PASS",documents=len(docs),rows=rows,totals=totals,panels=panels,native=native,native_final=native_final,seconds=time.perf_counter()-start,
  current_p78_fresh_full_result_and_ids_checked=True,closed_test_used=False))
 print("PANEL VALIDATION PASS",totals,flush=True)
if __name__=="__main__":validate("--development" in sys.argv)
