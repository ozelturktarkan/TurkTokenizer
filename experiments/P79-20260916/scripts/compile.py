import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p79_support import *
def compile_core():
 old=verify_old();inherited=[]
 changed={"main.rs","surface.rs","lexicon.rs","rules.rs","rule_values.rs"}
 for q in sorted((P78/"src").glob("*.rs")):
  if q.name in changed:continue
  assert q.read_bytes()==(BASE/"src"/q.name).read_bytes(),q.name
  inherited.append(q.name)
 def weights_block(p):
  s=p.read_text(encoding="utf-8-sig");return s[s.index("    let mut file=File::open(&args[1])?;"):s.index("    let dir=Path::new(&args[2]);")]
 assert weights_block(P78/"src/main.rs")==weights_block(BASE/"src/main.rs")
 assert sha(P71/"data/weights-f32.bin")==read(BASE/"data/setup.json")["weights_unchanged_sha256"]
 assert (BASE/"src/search_metadata.rs").is_file()
 args=[str(RUST),str(BASE/"src/main.rs"),"--edition=2021","-C","opt-level=3","-C","panic=abort","-C","strip=symbols","-C","codegen-units=1","-o",str(BASE/"bin/a1_search_v1.exe")]
 shared=[P71/"data/weights-f32.bin",*sorted((P73/"data").glob("*.bin")),*sorted((P74/"data").glob("*.bin")),P75/"data/kinds.json",*sorted((P76/"data").glob("*.bin")),*sorted((P77/"data").glob("*.bin"))]
 paths=[*sorted((BASE/"src").glob("*.rs")),*sorted((BASE/"scripts").glob("*")),*sorted((BASE/"data").glob("*"))]
 m=read(P78/"summary.json")
 write(BASE/"protocol-v1.json",dict(stage="P79-v1",files_sha256={q.relative_to(BASE).as_posix():sha(q) for q in paths if q.is_file()},
  shared_files_sha256={q.relative_to(BASE.parent).as_posix():sha(q) for q in shared},protected_files=old,prior_closure_sha256=sha(P78/"closure-receipt.json"),
  a1_contract_id=m["a1_contract_id"],a2_model_sha256=m["a2_model_sha256"],a3_manifest_sha256=m["a3_manifest_sha256"],
  raw_weights_sha256=sha(P71/"data/weights-f32.bin"),weights_bytes=4194304,weights_packing_used=False,weight_loading_unchanged=True,python=sys.version,
  rust=subprocess.check_output([str(RUST),"--version","--verbose"],text=True,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0)),
  compiler_arguments=args,inherited_modules_unchanged=inherited,
  previous_modules_changes={"main.rs":"Only module/command dispatch and P79 header/error labels; dense f32 load block checked unchanged.","surface.rs":"Initial helper visibility only.","lexicon.rs":"Expose replay entry lookup through existing map/cache/refs path.","rules.rs":"Expose Audit/Step/apply; existing rule algorithms unchanged.","rule_values.rs":"Derive Eq and Hash for exact seen-state equality; existing predicate equality unchanged."},
  ucrt_sha256=sha(Path("C:/Windows/System32/ucrtbase.dll")),python_math_sha256=sha(Path(sys.base_prefix)/"python311.dll"),
  criteria="537 JSON quote/SHA256 controls; 86 raw analyses; 288 explicit lower-budget comparisons; 242 typed replay paths plus invalid guards; 12 pilot cases; 2084 full regression documents with complete output/candidate-score/decision/ID/UTF8 equality; integrated full raw and replay equality with forbidden Python helpers; 69 warmed stress plans; 5 paired component CPU/wall samples.",
  scope="Native DFS/seen/budget/found/order, complete raw analyses/trace/fingerprints, typed replay, and existing P78 components. Python candidate projection/filtering, sentence assembly, public adapter and independent verifier remain. Native child RSS is not full tokenizer RSS.",
  search_history="Shared parent-linked history; each step retains only lexeme and its row predicate fields after full local check. Seen uses exact source surface/position/phase/row-ID/feature/paradigm key with equality, preserving LIFO expansion and per-entry visited scope.",
  scheduling="Frozen source class/row/MID/output order and strict budget inequalities. A1 candidate semantics, lexicon, IDs and A3/A2 weights/arithmetic unchanged.",
  selected_configuration=dict(allow_repeated=False,flags=["abbreviation","ability_scope","bound_possessive","closed_class","imperative","vowel_drop"],frozen_max_nodes=20000,frozen_max_candidates=256,frozen_max_steps=20),
  budget_fixture="Only a separate plain original Analyzer is assigned lower limits for edge controls; selected provider guard remains intact.",
  closed_test_used=False,new_accuracy_claim=False,model_changed=False,stable_selection_changed=False,no_working_set_trim=True))
 with (BASE/"logs/compile-v1.log").open("x",encoding="utf8") as f:
  result=subprocess.run(args,cwd=BASE,env=os.environ,stdout=f,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
 assert result.returncode==0,"preserved logs/compile-v1.log"
 write(BASE/"binary-v1.json",dict(sha256=sha(BASE/"bin/a1_search_v1.exe"),bytes=(BASE/"bin/a1_search_v1.exe").stat().st_size))
 print("COMPILE PASS",flush=True)
if __name__=="__main__":compile_core()
