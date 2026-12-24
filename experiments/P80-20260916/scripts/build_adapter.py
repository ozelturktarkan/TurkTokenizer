import sys,ast,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
def build():
 old=protected();changes={}
 text=(P78/"scripts/p78_support.py").read_text(encoding="utf-8-sig")
 text=text.replace('RUST=Path(', 'P78=BASE.parent/"P78-20260915"\nRUST=Path(')
 text=text.replace('p=read(BASE/"protocol-v1.json")','p=read(P78/"protocol-v1.json")').replace('assert sha(BASE/name)==h,name','assert sha(P78/name)==h,name')
 text=text.replace("executable=BASE/(","executable=P78/(").replace('ROW_INDEX=read(BASE/"data/row-indices.json")','ROW_INDEX=read(P78/"data/row-indices.json")')
 text=text.replace("from p78_data import","from p80_data import")
 original='assert bool(self.u32())==bool(codec and encodable(p,codec)),("rank encodable",p["key"])'
 assert text.count(original)==1
 text=text.replace(original,'native_can_encode=bool(self.u32()) # Native result; no Python duplicate computation.')
 text=text.replace('  from candidates_p21 import encodable\n','')
 text=text.replace('type/text adapter and verifier remain outside; not full tokenizer memory.','type/text adapter remain outside; P80 measures the whole process tree separately.')
 (BASE/"scripts/p80_native.py").write_text(text,encoding="utf8")
 (BASE/"scripts/p80_data.py").write_text((P78/"scripts/p78_data.py").read_text(encoding="utf-8-sig").replace("p78_support","p80_native"),encoding="utf8")
 for oldname,newname in [("bridge_previous.py","p80_previous.py"),("bridge.py","p80_bridge.py")]:
  text=(P78/"scripts"/oldname).read_text(encoding="utf-8-sig").replace("p78_support","p80_native").replace("from bridge_previous import","from p80_previous import")
  tree=ast.parse(text);removed=[]
  class StripVerification(ast.NodeTransformer):
   def visit_FunctionDef(self,node):
    if node.name=="reference_expansion" or oldname=="bridge_previous.py" and node.name=="install":
     removed.append(("unused function",node.name));return None
    return self.generic_visit(node)
   def visit_Expr(self,node):
    s=ast.unparse(node)
    if s.startswith("identical(") or s=="reference._cache.clear()":
     removed.append(("comparison",s));return None
    return self.generic_visit(node)
   def visit_Assign(self,node):
    target=ast.unparse(node.targets[0]);value=ast.unparse(node.value)
    # AST template expressions used by the original adapter are preserved.
    remove=(target in {"expected","expected_flags","old_scores","ordinary"} and not value.startswith("ast.parse("))
    remove=remove or target=="reference" and value.startswith("old_choose(")
    if remove:
     removed.append(("reference computation",ast.unparse(node)));return None
    return self.generic_visit(node)
   def visit_Assert(self,node):
    names={n.id for n in ast.walk(node) if isinstance(n,ast.Name)}
    refs=any(isinstance(n,ast.Attribute) and ast.unparse(n.value)=="self.reference" for n in ast.walk(node))
    if names & {"expected","expected_flags","ordinary","ref","reftr"} or refs:
     removed.append(("reference assertion",ast.unparse(node)));return None
    return self.generic_visit(node)
   def visit_For(self,node):
    if ast.unparse(node.target)=="(row, ref)":
     removed.append(("reference context-order loop",ast.unparse(node)));return None
    return self.generic_visit(node)
   def visit_If(self,node):
    if ast.unparse(node.test)=="details is not None":
     removed.append(("reference feature recomputation",ast.unparse(node)));return None
    return self.generic_visit(node)
  tree=StripVerification().visit(tree);ast.fix_missing_locations(tree)
  output=ast.unparse(tree)+"\n";ast.parse(output)
  # No original analyzer/scorer/gate/codec calculation remains in the measured adapter.
  forbidden=[]
  for node in ast.walk(tree):
   if isinstance(node,ast.Call):
    fn=ast.unparse(node.func)
    if fn in {"old_choose","old_gate","original_encodable","original_encode_path","original_prepare","original_protected","original_boundaries","reference_expansion","original"} or fn.startswith(("reference._","reference.lexicon.","self.reference.encode","self.reference.decode","self.reference.get","old_lex.seeds")):
     forbidden.append(fn)
  assert not forbidden,(newname,forbidden)
  (BASE/"scripts"/newname).write_text(output,encoding="utf8");changes[newname]=removed
 # Copy only pure classifier mathematics; no historical main/writer executes.
 t=ast.parse((SOURCE/"training_controls/architecture_p56/classify.py").read_text(encoding="utf-8-sig"))
 keep={"features","loss_gradient","fit","metrics","group_bootstrap"}
 body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in keep]
 header="import collections,hashlib,math,time\nfrom p80_common import dependencies\ndependencies()\nimport numpy as np\nfrom scipy.sparse import csr_matrix\nfrom scipy.special import expit\nDIMENSION=2**18\nSEEDS=[5601,5602,5603]\nSTEPS=200\nLR=.05\nL2=.001\n"
 (BASE/"scripts/classifier_math.py").write_text(header+"\n\n".join(ast.unparse(n) for n in body)+"\n",encoding="utf8")
 for name in ["task-train.json","task-eval.json","p55-inputs.json","resource-audit-plan.json"]:
  (BASE/"data"/name).write_bytes((P56/name).read_bytes())
 # Prove the existing P78 full regression includes the exact P56/P55 inputs.
 ref={}
 for q in sorted((SOURCE/"results_architecture_p59/regression").glob("all-baseline-*.jsonl")):
  for line in q.read_text(encoding="utf8").splitlines():
   row=json.loads(line);assert row["id"] not in ref;ref[row["id"]]=row
 current={}
 for line in (P78/"results/regression-v1.jsonl").read_text(encoding="utf8").splitlines():
  row=json.loads(line);e=ref[row["id"]]
  assert row["result_sha256"]==e["result_sha256"] and row["candidate_scores_sha256"]==e["candidate_scores_sha256"] and row["ids_equal"] and row["utf8_equal"]
  current[row["id"]]=row
 desired={d["id"] for d in read(P56/"task-train.json")+read(P56/"task-eval.json")+read(P56/"p55-inputs.json")}
 assert set(current)==desired and len(desired)==2084
 encoded={}
 for arm in ["p21","bpe32k","fallback2304"]:
  rows={}
  for q in sorted((P56/"encoded").glob(arm+"-*.jsonl")):
   for line in q.read_text(encoding="utf8").splitlines():
    r=json.loads(line);assert r["id"] not in rows;rows[r["id"]]=r
  assert len(rows)==2000
  encoded["p78" if arm=="p21" else arm]=rows
 write(BASE/"data/verified-task-ids.json",encoded)
 write(BASE/"data/reference-results.json",ref)
 write(BASE/"data/setup.json",dict(protected_files=old,adapter_reference_computations_removed=changes,
  p78_binary_sha256=sha(P78/"bin/a1_rules_v1.exe"),p78_closure_sha256=sha(P78/"closure-receipt.json"),p79_preserved_receipt_sha256=sha(P79/"release-receipt.json"),
  p56_receipt_sha256=sha(P56/"release-receipt.json"),p78_regression_sha256=sha(P78/"results/regression-v1.jsonl"),
  provenance="P78 frozen regression verifies all 2084 exact P55/P56 IDs and full P59 result/score digests. Classifier reruns use this verified cache; morphology is not re-run on all 2000 reviews. P80 freshly encodes all 84 panel texts and times the same fixed 14 texts.",
  corpus_helper_sha256=sha(SOURCE/"training_controls/architecture_p59/p59_support.py"),classifier_math_source_sha256=sha(SOURCE/"training_controls/architecture_p56/classify.py")))
 print("P80 SETUP PASS",old,"reference statements removed",{k:len(v) for k,v in changes.items()},flush=True)
if __name__=="__main__":build()
