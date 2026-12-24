from common import *
from neural import gradient_check
import datetime
def protect():
 out={}
 for name,base in [("P81",P81),("P82",P82)]:
  rec=read(base/"release-receipt.json")
  for rel,wanted in rec["files_sha256"].items():assert sha(base/rel)==wanted,(name,rel)
  for rel,wanted in rec.get("external_files_sha256",{}).items():assert sha(Path(rel))==wanted,(name,rel)
  out[name]=dict(files=len(rec["files_sha256"]),receipt_sha256=sha(base/"release-receipt.json"))
 lock=read(ROOT/"releases/p21-stable/lock.json")
 for rel,wanted in lock["files_sha256"].items():assert sha(ROOT/rel)==wanted,("P21",rel)
 out["P21"]=dict(files=len(lock["files_sha256"]),lock_sha256=sha(ROOT/"releases/p21-stable/lock.json"))
 return out
if __name__=="__main__":
 checks=gradient_check();write(BASE/"results/neural-gradient-check.json",checks)
 sources=[BASE/"protocol.json"]+sorted((BASE/"scripts").glob("*.py"))+sorted((BASE/"src").glob("*.rs"))+sorted((BASE/"data").glob("*"))+[BASE/"bin/template.exe"]
 external=[P82/"fixtures/corpus.json",P80/"data/task-train.json",P80/"data/task-eval.json",P80/"data/verified-task-ids.json",ROOT/"results_architecture_p56/bpe32k.json",DATA/"codec/lookup.bin",DATA/"codec/surfaces.bin",P82/"bin/libturktokenizer_p82.rlib"]
 write(BASE/"pre-training-freeze.json",dict(created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files_sha256={str(p.relative_to(BASE)):sha(p) for p in sources},external_files_sha256={str(p):sha(p) for p in external},protected=protect(),gradient_check=checks))
 print("PRETRAINING FREEZE PASS",flush=True)
 for seed in [8301,8302,8303]:
  logfile=BASE/"results"/f"train-{seed}.log"
  with logfile.open("x",encoding="utf8") as log:
   p=subprocess.Popen([sys.executable,"-B",str(BASE/"scripts/train.py"),str(seed)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",creationflags=subprocess.CREATE_NO_WINDOW)
   for line in p.stdout:log.write(line);log.flush();print(line,end="",flush=True)
   assert p.wait()==0,("training failed",seed)
 print("ALL TRAINING COMPLETE",flush=True)
