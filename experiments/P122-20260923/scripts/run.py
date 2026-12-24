
from common import *
import subprocess,time,platform,math
PROTOCOL_SHA="856948ae1755846dcc3dbc799d74f420806a9b70b771bb4b32528119e54bf8b6"

def execute(name,script,args=(),gpu=False):
 path=BASE/"logs"/(name+".log")
 log("START "+name);started=time.perf_counter()
 env=os.environ.copy()
 env["PYTHONPATH"]=str(ROOT/".deps-s06")
 with path.open("xb") as f:
  p=subprocess.run([str(PYTHON) if gpu else sys.executable,"-B","-X","utf8",str(BASE/"scripts"/script),*map(str,args)],env=env,cwd=str(BASE),stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 if p.returncode:raise RuntimeError(f"{name} failed code={p.returncode}; see {path}")
 log(f"END {name} seconds={time.perf_counter()-started:.1f}")

def main():
 assert sha(BASE/"controls/protocol.json")==PROTOCOL_SHA,"Preregistered protocol changed"
 control=read(BASE.parent/"completion-controller-v1/control.json")
 assert control.get("manual_experiment")==str(BASE)
 protocol=read(BASE/"controls/protocol.json")
 old=BASE.parent/"P119-20260923"
 receipt=read(old/"release-receipt.json")
 for rel,s in receipt["files_sha256"].items():assert sha(old/rel)==s,rel
 for p,s in receipt["external_files_sha256"].items():assert sha(p)==s,p
 external={str(old/"release-receipt.json"):sha(old/"release-receipt.json"),str(ROOT/"releases/p21-stable/lock.json"):sha(ROOT/"releases/p21-stable/lock.json"),str(ROOT/"releases/selected.json"):sha(ROOT/"releases/selected.json"),str(RUNTIME/"install-torch.json"):sha(RUNTIME/"install-torch.json")}
 write(BASE/"controls/execution-freeze.json",dict(at=now(),protocol_sha256=PROTOCOL_SHA,source_sha256={p.name:sha(p) for p in sorted((BASE/"scripts").glob("*.py"))},external_files_sha256=external,previous_receipt_validated=True,previous_own_count=len(receipt["files_sha256"]),previous_external_count=len(receipt["external_files_sha256"])))
 execute("model-tests-cpu","model_tests.py",["--device","cpu","--output",BASE/"results/model-tests-cpu.json"],True)
 execute("model-tests-cuda","model_tests.py",["--device","cuda","--output",BASE/"results/model-tests-cuda.json"],True)
 execute("microbatch-tests-cpu","microbatch_tests.py",["--device","cpu","--output",BASE/"results/microbatch-tests-cpu.json"],True)
 execute("microbatch-tests-cuda","microbatch_tests.py",["--device","cuda","--output",BASE/"results/microbatch-tests-cuda.json"],True)
 execute("teacher-tests","teacher_features.py",["--self-test"])
 execute("sources","prepare_data.py",["sources"])
 execute("teacher","teacher_features.py",["--input",BASE/"data/train.json","--output",BASE/"data/teacher.jsonl","--schema",BASE/"data/teacher-schema.json","--summary",BASE/"data/teacher-summary.json"])
 execute("packing","prepare_data.py",["pack"])
 # Frozen alternating arm order, same seeds/examples/steps in all arms.
 arms=protocol["arms"];seeds=protocol["seeds"];plan=[]
 for i,seed in enumerate(seeds):
  order=arms[i:]+arms[:i]
  if i%2:order=list(reversed(order))
  plan.extend((a,seed) for a in order)
 write(BASE/"controls/training-plan.json",dict(order=plan,data_hashes={p.name:sha(p) for p in (BASE/"data").iterdir() if p.is_file()},external_evaluation_not_seen_by_training=True))
 for arm,seed in plan:execute(f"train-{arm}-{seed}","train_lm.py",["--arm",arm,"--seed",seed],True)
 # No external evaluation runs until every planned model has finished.
 trainings=[read(BASE/f"results/train-{a}-{s}.json") for a,s in plan]
 for seed in seeds:
  group=[x for x in trainings if x["seed"]==seed]
  for key in ["initial_state_sha256","order_sha256","steps","total_target_tokens"]:
   assert len({x[key] for x in group})==1,(seed,key)
  assert all(x["parameters"]==group[0]["parameters"] for x in group)
 write(BASE/"results/training-equality.json",dict(status="PASS",seeds=seeds,arms=arms,all_core_initializations_and_example_orders_match=True,no_evaluation_during_training=True,parameters=trainings[0]["parameters"]))
 for arm,seed in plan:execute(f"eval-{arm}-{seed}","evaluate_lm.py",["--checkpoint",BASE/f"models/{arm}-{seed}.pt","--data",BASE/"data/eval.json","--output",BASE/f"results/eval-{arm}-{seed}.json","--batch-size","16","--device","cuda"],True)
 execute("statistics","statistics_report.py",[],True)
 execute("seal","seal.py")
 log("P122 COMPLETE")

if __name__=="__main__":
 try:main()
 except Exception as e:
  if not (BASE/"failure.json").exists():write(BASE/"failure.json",dict(at=now(),error=repr(e)))
  raise

