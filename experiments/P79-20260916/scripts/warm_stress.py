import sys,time
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/"scripts"))
from p79_support import *
from bridge import install
from cases import stress_cases
def shape(plan):return dict(text=plan.text,units=[(u.start,u.end,u.kind,u.group,u.index) for u in plan.units],groups=plan.groups)
from p60_support import CASES,object_digest
from context_p21 import prepare_text
from segmentation_s02 import spans
from s06e_r4bpe import protected_spans
from boundary_p21 import boundaries
import optimized_p68
verify_protocol()
write(BASE/"warm-stress-run-v1.json",dict(reason="Check largest raw plans after native A1 lexical lookup/admission and transitions/context/predicates/local/next/final checks, full DFS/raw analysis/fingerprints and typed replay, A3/A2 and codec code paths have executed in the same native process, including cumulative allocator state.",
 script_sha256=sha(__file__),protocol_sha256=sha(BASE/"protocol-v1.json"),binary_sha256=sha(BASE/"bin/a1_search_v1.exe"),
 input_definition="One text made by joining the existing 12 pilot cases with newline, then all 23 predefined stress plans in three consecutive cycles; no model/threshold/source changes.",
 input_sources_sha256={str(p.relative_to(BASE)):sha(p) for p in [BASE/"scripts/cases.py",BASE/"scripts/bridge.py",BASE/"scripts/experiment.py"]},
 no_working_set_trim=True,closed_test_used=False,not_a_speed_benchmark=True))
m=optimized_p68.load(feature_limits=optimized_p68.FeatureCacheLimits(2048,2048,0))
warm_text="\n".join(CASES);expected=m.analyze_sentence(warm_text)
c=Client();restore,counter=install(m,c);actual=m.analyze_sentence(warm_text)
identical(actual,expected,"warm model complete result");assert m.decode(actual["input_ids"])==warm_text
phases=[dict(phase="all_components_warm",memory=c.checkpoint())];rows=[]
for cycle in range(1,4):
 for index,text in enumerate(stress_cases()):
  result=c.plans([text])[0];plan=prepare_text(text)
  identical(shape(result["plan"]),shape(plan),"warm stress plan")
  identical(result["protected"],protected_spans(text),"warm stress protected")
  identical(result["boundary"],boundaries(plan),"warm stress boundary")
  identical(c.segment([text])[0],[(s.start,s.end,s.kind) for s in spans(text)],"warm stress segmentation")
  rows.append(dict(cycle=cycle,case=index,characters=len(text),utf8_bytes=len(text.encode()),memory=c.checkpoint()))
 phases.append(dict(phase="stress_cycle_"+str(cycle),memory=c.checkpoint()))
 print("WARM STRESS CYCLE",cycle,phases[-1]["memory"],flush=True)
restore();assert m.verify_integrity();m.close()
write(BASE/"results/warm-stress-v1.json",dict(status="PASS",warm_result_sha256=object_digest(actual),warm_text_sha256=hashlib.sha256(warm_text.encode()).hexdigest(),
 cycles=3,stress_plan_calls=len(rows),counters=counter,checkpoints=phases,rows=rows,memory=c.close(),no_working_set_trim=True))
print("WARM STRESS PASS",flush=True)

