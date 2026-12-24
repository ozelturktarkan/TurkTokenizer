import sys,difflib,ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p79_support import *
def audit():
 p=verify_protocol();old=verify_old()
 differences={}
 for name in ["surface.rs","lexicon.rs","rules.rs","rule_values.rs","main.rs"]:
  a=(P78/"src"/name).read_text(encoding="utf-8-sig");b=(BASE/"src"/name).read_text(encoding="utf-8-sig")
  differences[name]="".join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile="P78/"+name,tofile="P79/"+name))
 assert (P78/"src/surface.rs").read_text(encoding="utf-8-sig").replace("fn initial(","pub fn initial(")==(BASE/"src/surface.rs").read_text(encoding="utf-8-sig")
 funcs={}
 for filename in ["typed_candidates_p21.py","surface_candidates_p21.py"]:
  tree=ast.parse((SOURCE/filename).read_text(encoding="utf-8-sig"))
  funcs[filename]=[dict(name=n.name,start=n.lineno,end=n.end_lineno) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
 write(BASE/"reporting/source-audit.json",dict(status="PASS",frozen_protocol_sha256=sha(BASE/"protocol-v1.json"),protected_files=old,
  module_diffs=differences,source_functions=funcs,
  remaining_native_migration="Surface candidate projection from raw analyses (parts/events/key, quotes, inherited bound possessive, name-reading provenance), typed filter/dedup/rankable encodability, sentence assembly/public runtime. Preserve exact ordering/preference keys and all existing score/decision semantics.",
  no_weight_packing=True,full_context_consumer_review="Historical contexts are read only by next_ok (previous row right next fields) and final_ok (row left/right fields, direct agreement injection, first lexeme == değil). Transition/context construction does not read historical contexts; full local check runs before retained-context pruning."))
 print(json.dumps(differences,ensure_ascii=False,indent=2))
if __name__=="__main__":audit()
