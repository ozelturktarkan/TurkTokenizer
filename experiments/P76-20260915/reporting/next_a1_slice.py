import sys,json,hashlib
from pathlib import Path
B=Path(__file__).resolve().parents[1]
S=Path("C:/TurkTokenizer")
prior=B.parent/"P75-20260915/data/a1-remaining-inventory.json"
inv=json.loads(prior.read_text(encoding="utf8"))
names=["_initial","_classes","_changed_stem","_prefix_ok"]
files=["surface_candidates_p21.py","grammar_p10.py","grammar_p9.py","analyzer_s05.py","r2_analyzer.py","upstream/base/src/r5/engine.py","upstream/base/src/r5/lexicon.py"]
record=dict(stage="P76",status="NEXT_SLICE_SOURCE_MAP_ONLY_NOT_IMPLEMENTED",
 prior_inventory_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),
 completed_runtime=["Frozen lexical table access","Lexicon.seeds + ordered bound prefix matches","grammar_p11._entry_allowed"],
 completed_helper_not_used_in_runtime=["r5.lexicon.Lexicon.seed_variants: native command22 verified, Python prefix hooks still call Python helper"],
 proposed_next_methods={n:inv["resolved_methods"][n] for n in names},
 sources_sha256={n:hashlib.sha256((S/n).read_bytes()).hexdigest() for n in files},
 dependencies=["Node fields and sorted feature tuples","Provider flags","compound_roots","S05 DIM_STEMS and _as_if/_zero_nominal",
 "Same record surface/class/morpheme/output_pos/generator_policy","Exact lexical licenses","P72 NFC/Turkish lower plus phonetic âîû mapping,last_vowel,harmonic_i"],
 rules=["Port full super() chains, not just topmost body","Preserve class list order and first-occurrence dedup","Preserve trace rule ID order and empty/None results",
 "Initial compound/possessive/closed-class phases and feature ordering must match","Prefix viability is not permission to invent a new surface transition"],
 test_plan=["Compare all initial Lexeme states","Exercise phase/attribute/zero-copula/imperative branches from every source hook",
 "Compare live helper calls during real regression, including rejected prefixes","Use native helper results in A1; compare full candidates/scores/decisions/IDs/UTF8"],
 other_remaining=["Input normalization/early rejection","Transitions/context/conditions","DFS budgets,visited keys,path IDs","Projection/quote slots/canonical paths","Typed replay","Final output/preference serialization"],
 runtime_note="P68 verification model includes P66 Cython functions that still require Python objects/runtime. They are outside the standalone Rust process RSS.",
 closed_test_opened=False,no_new_runtime_or_accuracy_claim=True)
with (B/"reporting/next-a1-slice.json").open("x",encoding="utf8") as f:json.dump(record,f,ensure_ascii=False,indent=2)
print("NEXT SOURCE MAP SAVED")