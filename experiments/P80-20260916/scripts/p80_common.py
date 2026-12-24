import os,sys,json,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
P56=SOURCE/"results_architecture_p56"
P78=BASE.parent/"P78-20260915"
P79=BASE.parent/"P79-20260916"
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",
 OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",TOKENIZERS_PARALLELISM="false")
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def write(p,v):
 with Path(p).open("x",encoding="utf8") as f:json.dump(v,f,ensure_ascii=False,indent=2)
def dependencies():
 sys.path[:0]=[str(SOURCE/".deps-p56"),str(SOURCE/".deps-s06"),str(SOURCE)]
def protected():
 counts={}
 for stage,base,receipt in [("P78",P78,"closure-receipt.json"),("P79",P79,"release-receipt.json")]:
  obj=read(base/receipt)
  for name,wanted in obj["files_sha256"].items():assert sha(base/name)==wanted,(stage,name)
  counts[stage]=len(obj["files_sha256"])
 obj=read(P56/"release-receipt.json")
 for key,base in [("source_sha256",SOURCE),("artifact_sha256",P56),("documentation_sha256",SOURCE)]:
  for name,wanted in obj[key].items():assert sha(base/name)==wanted,("P56",name)
 counts["P56"]=sum(len(obj[k]) for k in ["source_sha256","artifact_sha256","documentation_sha256"])
 for label,base in [("c_source",SOURCE),("p69",BASE.parent/"P69-20260915")]:
  items=read(BASE.parent/"P70-20260915/source-protection.json")[label]
  for name,wanted in items.items():assert sha(base/name)==wanted,(label,name)
  counts[label]=len(items)
 return counts
def verify():
 p=read(BASE/"protocol-v1.json")
 for n,h in p["files_sha256"].items():assert sha(BASE/n)==h,n
 assert sha(P78/"bin/a1_rules_v1.exe")==p["p78_binary_sha256"]
 return p
