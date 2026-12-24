import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p78_support import *
def compile_core():
 old=verify_old();inherited=[]
 for q in sorted((P77/"src").glob("*.rs")):
  if q.name in {"main.rs","surface.rs","lexicon.rs"}:continue
  assert q.read_bytes()==(BASE/"src"/q.name).read_bytes(),q.name
  inherited.append(q.name)
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a1_rules_v1.exe")]
 shared=[P71/"data/weights-f32.bin",*sorted((P73/"data").glob("*.bin")),*sorted((P74/"data").glob("*.bin")),P75/"data/kinds.json",*sorted((P76/"data").glob("*.bin")),*sorted((P77/"data").glob("*.bin"))]
 paths=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*")),*sorted((BASE/"data").glob("*"))]
 m=read(P77/"summary.json")
 write(BASE/"protocol-v1.json",dict(stage="P78-v1",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths if q.is_file()},
  shared_files_sha256={q.relative_to(BASE.parent).as_posix():sha(q) for q in shared},
  prior_receipts={f"P{i}":sha(BASE.parent/f"P{i}-20260915/release-receipt.json") for i in range(70,78)},protected_files=old,
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),python=sys.version,
  rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)),
  compiler_arguments=args,inherited_modules_unchanged=inherited,
  previous_surface_changes="Field/helper visibility only; unchanged algorithm.",
  previous_lexicon_changes="Expose by_stem through the existing map/cache/refs decoding path; unchanged lexical tables and cache policy.",
  ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),
  criteria="All active 742 rows/752 row-mid options across deterministic diverse reached states: transition None/empty/output values/order, contexts including key order, local/full checks; reached final and next obligations; pronunciation entries; three-valued predicate controls; every 876 record across 16 vowel/voiceless combinations and absent contexts; 12 pilot and 2084 full regression output/candidate/all scores/decision/ID/UTF8; full raw analysis and traversal; same-process warm stress.",
  scope="Native P78 transition/context/predicate/local/next/final checks and per-state expansion, plus all P77 components. Python DFS/projection/replay loops, result assembly and verifier remain; not full tokenizer RSS.",
  scheduling="Each native state expansion traverses frozen classes and records in source order, filters transitions/prefix/next/license/local and returns ordered viable branches. Python original stack/seen/budget/found/sorting stays unchanged. Replay uses the same native single-step route.",
  verification_detail="Integrated comparison covers every expansion's pruning-stage counts, viable transition tuples/contexts/key order, final predicates and full raw results. Discarded transition tuples also checked in helper suite, not individually exported during full corpus.",
  selected_configuration=dict(allow_repeated=False,flags=read(BASE/"data/rules-build.json")["flags"],frozen_max_nodes=20000,frozen_max_candidates=256,frozen_max_steps=20),
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
  result=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert result.returncode==0,"preserved logs/compile-v1.log"
 write(BASE/"binary-v1.json",dict(sha256=sha(BASE/"bin/a1_rules_v1.exe")))
 print("COMPILE PASS",flush=True)
if __name__=="__main__":compile_core()
