import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
from components import component
from resources import tree
def benchmark(arm,cycle):
 verify()
 docs=read(BASE/"data/p55-inputs.json");ordinals=read(BASE/"data/resource-audit-plan.json")["ordinals"]
 chosen=[d for d in docs if d["ordinal"] in ordinals];assert len(chosen)==14
 before=tree();start=time.perf_counter();m=component(arm);load_s=time.perf_counter()-start;after_load=tree()
 measurements=[];phases=[];native=[]
 try:
  # Same 14 inputs: first encounter acts as the one full warm-up, then two timed repeats.
  for repeat in [-1,0,1]:
   for d in chosen:
    start=time.perf_counter();ids=m.encode(d["text"]);enc=time.perf_counter()-start
    start=time.perf_counter();text=m.decode(ids);dec=time.perf_counter()-start
    assert text.encode("utf8")==d["text"].encode("utf8"),d["id"]
    if arm in {"p78","legacy_p21"}:assert ids==d["p21_ids"],d["id"]
    measurements.append(dict(id=d["id"],ordinal=d["ordinal"],repeat=repeat,tokens=len(ids),encode_seconds=enc,decode_seconds=dec))
   phases.append(dict(repeat=repeat,memory=tree()))
   if arm=="p78":native.append(dict(repeat=repeat,**m.native_state()))
   print("BENCH",cycle,arm,"pass",repeat,"encode",round(sum(x["encode_seconds"] for x in measurements if x["repeat"]==repeat),6),"tree MiB",round(phases[-1]["memory"]["summed_working_set_bytes"]/2**20,3),flush=True)
  vocab=m.vocabulary_size
 finally:m.close()
 write(BASE/f"results/benchmark-{cycle}-{arm}.json",dict(status="PASS",arm=arm,cycle=cycle,vocabulary_size=vocab,load_seconds=load_s,memory_before=before,memory_after_load=after_load,phases=phases,
  measurements=measurements,native_checkpoints=native,native_final=getattr(m,"native_final",None),first_encounter_14=True,warm_repeats=2,roundtrip_calls=42,
  p21_saved_ids_equal=arm in {"p78","legacy_p21"},interpreter_startup_included=False,verification_computation_inside_timing=False,
  scope="Application implementation comparison; P78 Rust binary plus P68 Python host/remaining loops/IPC. Host retains original loader/model objects for binding restoration; no duplicate original inference is executed. No inference about standalone minimal native RSS."))
if __name__=="__main__":benchmark(sys.argv[1],int(sys.argv[2]))
