import sys,subprocess,datetime,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
PYTHON=SOURCE/"packaging/p21_beta/.validation/venv/Scripts/python.exe"
def run(name,args):
 print("START",name,datetime.datetime.now().isoformat(timespec="seconds"),flush=True)
 with (BASE/"logs"/(name+".log")).open("x",encoding="utf8") as log:
  p=subprocess.Popen([str(PYTHON),"-I","-B","-u","-X","utf8",str(BASE/"scripts"/args[0]),*args[1:]],cwd=str(BASE),env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",creationflags=subprocess.CREATE_NO_WINDOW)
  for line in p.stdout:
   log.write(line);log.flush();print(line,end="",flush=True)
  code=p.wait()
 assert code==0,(name,code)
 print("DONE",name,flush=True)
def freeze_v2():
 protocol=verify();checks=protected()
 import p80_native
 checks.update(p80_native.verify_old());p80_native.verify_protocol()
 files={str(p.relative_to(BASE)).replace("\\","/"):sha(p) for root in [BASE/"scripts",BASE/"data"] for p in sorted(root.rglob("*")) if p.is_file()}
 write(BASE/"protocol-v2.json",dict(stage="P80 measurement launcher environment correction",previous_protocol_sha256=sha(BASE/"protocol-v1.json"),files_sha256=files,
  interpreter=str(PYTHON),interpreter_sha256=sha(PYTHON),pyvenv_cfg_sha256=sha(PYTHON.parents[1]/"pyvenv.cfg"),
  amendment="All benchmark, validation and classifier workers run with original P56 installed venv Python 3.11.9; its P21 subprocess can import its existing NumPy. Same interpreter for all arms. No model, algorithm, adapter, dataset or measurement change.",
  reason="v1 legacy P21 failed during load with ModuleNotFoundError numpy under base Python; no timings or model outputs were collected.",
  failed_log_sha256=sha(BASE/"logs/benchmark-1-legacy_p21.log"),benchmark_order=protocol["benchmark_order"],protected_counts=checks))
 print("V2 FROZEN",len(files),flush=True)
if __name__=="__main__":
 freeze_v2();protocol=verify()
 v2=read(BASE/"protocol-v2.json")
 for name,wanted in v2["files_sha256"].items():assert sha(BASE/name)==wanted,name
 for cycle,arms in enumerate(protocol["benchmark_order"],1):
  for arm in arms:run(f"v2-benchmark-{cycle}-{arm}",["benchmark.py",arm,str(cycle)])
 run("v2-panel-validation",["validate.py"])
 run("v2-classification",["classify.py"])
 checks=protected()
 import p80_native
 checks.update(p80_native.verify_old());p80_native.verify_protocol();verify()
 for name,wanted in v2["files_sha256"].items():assert sha(BASE/name)==wanted,name
 write(BASE/"results/final-protection.json",dict(status="PASS",counts=checks,closed_test_used=False,measurement_protocol="protocol-v2.json"))
 print("ALL P80 RUNS PASS",flush=True)
