import sys,ast
from pathlib import Path
b=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(b/"scripts"))
from p77_support import *
old=read(P75/"data/a1-remaining-inventory.json")
ported={"_initial","_classes","_changed_stem","_prefix_ok"}
focus={"_transition","_context","_next_ok","_final_ok","_local_ok"}
entries=[]
for group in old["hierarchy"]:
 methods=[m for m in group["methods"] if m["name"] in focus]
 if methods:entries.append(dict(owner=group["owner"],source=group["source"],methods=methods))
sources=dict(old["source_sha256"])
sources["upstream/base/src/r5/conditions.py"]=sha(SOURCE/"upstream/base/src/r5/conditions.py")
for name,h in sources.items():assert sha(SOURCE/name)==h
write(BASE/"reporting/next-a1-slice-complete.json",dict(stage="P78 planning only",prior_inventory_sha256=sha(P75/"data/a1-remaining-inventory.json"),
 sources_sha256=sources,ported_p77=sorted(ported),next_method_chains=entries,
 next_method_bodies=sum(len(g["methods"]) for g in entries),
 next_source_lines=sum(m["lines"] for g in entries for m in g["methods"]),
 contract="Port frozen execution only. Keep all records, labels, IDs, rules, transition tuples, context sets, candidate order and budgets. No retraining or corpus redesign.",
 inputs_needed=["All Node fields, ordered immutable IDs/mids/contexts/traces and feature pairs","Frozen row context/policy/morpheme/output fields","Existing provider small maps, lexical classes and flags"],
 verification=["Reference every tuple/None transition and every context dict/set","Exercise every effective super implementation and negative branches","Use native results in both DFS and typed replay","Compare full raw visited-node and completion values; full candidate/output/score/ID regression"],
 remaining_after=["DFS and raw early input handling","Candidate projection and typed replay","Preference/name provenance JSON and production API/result assembly"],
 note="Read-only source map, not an implementation or new rule change. P77 verification adapter still uses Python full Node storage and transition/context/search."
))
print("NEXT SOURCE MAP",sum(len(g["methods"]) for g in entries),flush=True)