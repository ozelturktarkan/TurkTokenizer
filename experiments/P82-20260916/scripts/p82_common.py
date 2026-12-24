import os,sys,json,hashlib,subprocess,struct,shutil,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
SOURCE=Path("C:/TurkTokenizer")
P80=BASE.parent/"P80-20260916";P79=BASE.parent/"P79-20260916";P78=BASE.parent/"P78-20260915"
RUST=Path("C:/Users/LocalUser/.rustup/toolchains/stable-x86_64-pc-windows-msvc/bin/rustc.exe")
sys.dont_write_bytecode=True
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1")
sys.path[:0]=[str(SOURCE),str(SOURCE/".deps-s06"),str(SOURCE/"training_controls/architecture_p60")]
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def write(p,obj):
 with Path(p).open("x",encoding="utf8") as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def earlier_protected():
 counts={}
 for label,b,receipt,key in [("P78",P78,"closure-receipt.json","files_sha256"),("P79",P79,"release-receipt.json","files_sha256"),("P80",P80,"release-receipt.json","files_sha256")]+[(f"P{n}",BASE.parent/f"P{n}-20260915","release-receipt.json","experiment_files_sha256" if n==70 else "files_sha256") for n in range(70,78)]:
  r=read(b/receipt)
  for name,h in r[key].items():assert sha(b/name)==h,(label,name)
  counts[label]=len(r[key])
 for label,b in [("c_source",SOURCE),("p69",BASE.parent/"P69-20260915")]:
  mapping=read(BASE.parent/"P70-20260915/source-protection.json")[label]
  for name,h in mapping.items():assert sha(b/name)==h,(label,name)
  counts[label]=len(mapping)
 return counts


P81=BASE.parent/"P81-20260916"
DATA=P81/"data"
def protected():
 counts=earlier_protected()
 r=read(P81/"release-receipt.json")
 for n,h in r["files_sha256"].items():assert sha(P81/n)==h,("P81",n)
 for n,h in r["external_files_sha256"].items():assert sha(Path(n))==h,("P81 note",n)
 counts["P81"]=len(r["files_sha256"]);counts["P81_external"]=len(r["external_files_sha256"])
 return counts
