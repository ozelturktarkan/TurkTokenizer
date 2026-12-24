import sys,subprocess,datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from p80_common import *
def run(name,args):
 print("START",name,datetime.datetime.now().isoformat(timespec="seconds"),flush=True)
 with (BASE/"logs"/(name+".log")).open("x",encoding="utf8") as log:
  p=subprocess.Popen([sys.executable,"-I","-B","-u","-X","utf8",str(BASE/"scripts"/args[0]),*args[1:]],cwd=str(BASE),env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",creationflags=subprocess.CREATE_NO_WINDOW)
  for line in p.stdout:
   log.write(line);log.flush();print(line,end="",flush=True)
  code=p.wait()
 assert code==0,(name,code)
 print("DONE",name,flush=True)
if __name__=="__main__":
 if not (BASE/"protocol-v1.json").exists():run("freeze",["freeze.py"])
 protocol=verify()
 for cycle,arms in enumerate(protocol["benchmark_order"],1):
  for arm in arms:run(f"benchmark-{cycle}-{arm}",["benchmark.py",arm,str(cycle)])
 run("panel-validation",["validate.py"])
 run("classification",["classify.py"])
 checks=protected()
 import p80_native
 checks.update(p80_native.verify_old());p80_native.verify_protocol();verify()
 write(BASE/"results/final-protection.json",dict(status="PASS",counts=checks,closed_test_used=False))
 print("ALL P80 RUNS PASS",flush=True)
