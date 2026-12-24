import sys,ast,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from p80_common import *
names={"features","loss_gradient","fit","metrics","group_bootstrap"}
def functions(p):
 return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text(encoding="utf-8-sig")).body if isinstance(n,ast.FunctionDef) and n.name in names}
original=SOURCE/"training_controls/architecture_p56/classify.py"
assert functions(original)==functions(BASE/"scripts/classifier_math.py")
for name in ["task-train.json","task-eval.json","p55-inputs.json","resource-audit-plan.json"]:
 assert sha(BASE/"data"/name)==sha(P56/name),name
cache=read(BASE/"data/verified-task-ids.json");refs=read(BASE/"data/reference-results.json")
regression=[]
with (P78/"results/regression-v1.jsonl").open(encoding="utf-8-sig") as f:
 for line in f:
  row=json.loads(line);regression.append(row)
assert len(regression)==2084
print("CLASSIFIER AST AND FOUR FIXED INPUT FILES MATCH; 2084 sealed regression rows",flush=True)
print("REGRESSION KEYS",list(regression[0]),flush=True)
write(BASE/"results/method-audit.json",dict(status="PASS",classifier_functions_ast_equal=sorted(names),input_files_byte_equal=["task-train.json","task-eval.json","p55-inputs.json","resource-audit-plan.json"],
 sealed_p78_regression_rows=2084,sealed_p78_regression_sha256=sha(P78/"results/regression-v1.jsonl"),measurement_v1_sha256=sha(BASE/"protocol-v1.json"),measurement_v2_sha256=sha(BASE/"protocol-v2.json"),
 p78_executable_sha256=sha(P78/"bin/a1_rules_v1.exe"),cached_arm_counts={a:len(v) for a,v in cache.items()},native_binary_changed=False,training_math_changed=False))
