import sys,cProfile,pstats,time
from pathlib import Path
b=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(b/"scripts"))
from p77_support import *
from bridge import install
from p60_support import corpus,reference_rows,Trace,object_digest
import optimized_p68
d=corpus()[100];expected=reference_rows()[d["id"]]
m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0));c=Client();restore,counter=install(m,c)
pr=cProfile.Profile();start=time.perf_counter();pr.enable();r=m.analyze_sentence(d["text"]);pr.disable()
assert object_digest(r)==expected["result_sha256"] and m.decode(r["input_ids"])==d["text"]
restore();assert m.verify_integrity();m.close()
write(BASE/"results/development-profile.json",dict(status="PASS",id=d["id"],scope="One regression document under cProfile to diagnose verification cost, not a speed benchmark.",seconds=time.perf_counter()-start,memory=c.close(),counters=counter,script_sha256=sha(__file__)))
with (BASE/"logs/development-profile.log").open("x",encoding="utf8") as f:
 pstats.Stats(pr,stream=f).strip_dirs().sort_stats("cumulative").print_stats(45)
 pstats.Stats(pr,stream=f).strip_dirs().sort_stats("tottime").print_stats(25)
print("PROFILE COMPLETE",flush=True)