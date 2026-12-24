from pathlib import Path
import os,sys,json,hashlib,datetime,contextlib,importlib.metadata
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
EXP=BASE.parent; OLD=EXP/"P136-20261125"; PLAN=EXP/"P138-PLAN-20261126"
if not __debug__: raise RuntimeError("P138 requires Python assertions enabled")
RUNTIME=EXP/"hf-runtime-v1";MODEL=RUNTIME/"Qwen3-0.6B-Base";PYTHON=RUNTIME/"venv/Scripts/python.exe"
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),
 HF_HOME=str(RUNTIME/"hf-cache"),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
 TOKENIZERS_PARALLELISM="false",PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",
 OMP_NUM_THREADS="4",MKL_NUM_THREADS="4",OPENBLAS_NUM_THREADS="1",CUBLAS_WORKSPACE_CONFIG=":4096:8",
 TURKTOKENIZER_LOOKUP_INDEX=str(EXP/"P111-20260923/data/lookup-index.bin"))
sys.dont_write_bytecode=True
os.environ.pop("P131_TRAIN_REQUEST",None)
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def save(p,x):
 p=Path(p);tmp=p.with_suffix(p.suffix+".tmp")
 with tmp.open("w",encoding="utf8",newline="\n") as f:
  json.dump(x,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def jsonl(p,rows):
 with Path(p).open("w",encoding="utf8",newline="\n") as f:
  for r in rows:f.write(json.dumps(r,ensure_ascii=False)+"\n")
def rows(p):return [json.loads(s) for s in Path(p).read_text(encoding="utf8").splitlines()]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def log(s):
 line=now()+" "+s;print(line,flush=True)
 with (BASE/"logs/preparation.log").open("a",encoding="utf8") as f:f.write(line+"\n")
def state(phase,**kw):save(BASE/"STATUS.json",dict(at=now(),phase=phase,model_predictions=0,optimizer_steps=0,**kw))
def config():return read(BASE/"protocol.json")
def sources():
 pp=[BASE/"protocol.json",BASE/"external-sources.json",BASE/"README.txt",*sorted(BASE.glob("*.cmd")),*sorted((BASE/"scripts").glob("*.py"))]
 return {p.relative_to(BASE).as_posix():sha(p) for p in pp}
def versions():
 v={k:importlib.metadata.version(k) for k in ("torch","transformers","peft","tokenizers")}
 expected=config()["runtime"]["versions"]|{"tokenizers":config()["implementation"]["tokenizers_version"]}
 assert v==expected,(v,expected);return v
def verify_external():
 pins=read(BASE/"external-sources.json")["files_sha256"]
 for p,h in pins.items():assert sha(p)==h,p
 lock=read(ROOT/"releases/p21-stable/lock.json")
 assert sha(ROOT/"releases/p21-stable/lock.json")==config()["frozen"]["p21_lock_sha256"]
 for rel,h in lock["files_sha256"].items():assert sha(ROOT/rel)==h,rel
 assert sha(Path(config()["frozen"]["checkpoint"]))==config()["frozen"]["checkpoint_sha256"]
 assert not read(EXP/"completion-controller-v1/control.json")["enabled"]
 return dict(status="PASS",pinned_files=len(pins),p21_locked_files=len(lock["files_sha256"]),versions=versions())
def verify_data():
 m=read(BASE/"data/manifest.json")
 from readout import validate_readout
 validate_readout(m["label_token_ids"])
 for rel,h in m["files_sha256"].items():assert sha(BASE/"data"/rel)==h,rel
 assert m["sources"]=={rel:sha(BASE/rel) for rel in m["sources"]}
 return m
def verify_ready():
 r=read(BASE/"controls/ready.json");assert r["status"]=="READY_NO_MODEL_INFERENCE"
 assert r["sources"]==sources(),"Package source changed after checks"
 assert r["data_manifest_sha256"]==sha(BASE/"data/manifest.json")
 verify_data()
 for rel,h in r["checks_sha256"].items():assert sha(BASE/rel)==h,rel
 return r
def tensor_hash(named):
 import torch
 h=hashlib.sha256()
 for name,p in sorted(named):
  h.update(name.encode());h.update(str(p.dtype).encode());h.update(str(tuple(p.shape)).encode())
  h.update(p.detach().contiguous().view(torch.uint8).cpu().numpy().tobytes())
 return h.hexdigest()
@contextlib.contextmanager
def job_lock():
 import msvcrt
 p=EXP/"completion-controller-v1/worker.lock";assert p.exists()
 f=p.open("r+b");f.seek(0)
 try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
 except OSError:f.close();raise RuntimeError("Another experiment owns worker.lock")
 try:yield
 finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1);f.close()
def deny_model_loading():
 class Deny:
  def find_spec(self,fullname,path=None,target=None):
   if fullname.split(".")[0] in ("transformers","peft","model_adapter"):
    raise RuntimeError("SLM/model loading forbidden during preparation or checks")
 guard=Deny();sys.meta_path.insert(0,guard);return guard
