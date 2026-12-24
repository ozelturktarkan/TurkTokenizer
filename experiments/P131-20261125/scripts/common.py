from pathlib import Path
import os,sys,json,hashlib,datetime,contextlib
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
EXP=BASE.parent; PLAN=EXP/"P131-PLAN-20261125"; OLD=EXP/"P129-20260924"
NATIVE=EXP/"P128-20260924"; RUNTIME=EXP/"hf-runtime-v1"
MODEL=RUNTIME/"Qwen3-0.6B-Base"; PYTHON=RUNTIME/"venv/Scripts/python.exe"
ARMS=("P","E","N","X")
os.environ.update(TEMP=str(BASE/"tmp"),TMP=str(BASE/"tmp"),TMPDIR=str(BASE/"tmp"),
 HF_HOME=str(RUNTIME/"hf-cache"),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
 TOKENIZERS_PARALLELISM="false",PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",
 OMP_NUM_THREADS="4",MKL_NUM_THREADS="4",OPENBLAS_NUM_THREADS="1",CUBLAS_WORKSPACE_CONFIG=":4096:8",
 TURKTOKENIZER_LOOKUP_INDEX=str(EXP/"P111-20260923/data/lookup-index.bin"))
sys.dont_write_bytecode=True
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(p,x):
 p=Path(p);tmp=p.with_name(p.name+".tmp")
 with tmp.open("w",encoding="utf8",newline="\n") as f:json.dump(x,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def log(x):print(now(),x,flush=True)
def config():return read(BASE/"protocol.json")
def rows(part):
 with (BASE/"data"/(part+".jsonl")).open(encoding="utf8") as f:return [json.loads(x) for x in f]
def state(phase,**kw):save(BASE/"STATUS.json",dict(at=now(),phase=phase,**kw))
def source_hashes():
 pp=[BASE/"protocol.json",BASE/"README.txt",BASE/"BASLAT.cmd",BASE/"DURDUR.cmd",
     BASE/"external-sources.json",*sorted((BASE/"scripts").glob("*.py"))]
 return {p.relative_to(BASE).as_posix():sha(p) for p in pp}
def verify_external():
 pin=read(BASE/"external-sources.json")
 for p,h in pin["files_sha256"].items():assert sha(p)==h,p
 lock=read(ROOT/"releases/p21-stable/lock.json")
 assert sha(ROOT/"releases/p21-stable/lock.json")==config()["frozen"]["p21_lock_sha256"]
 for rel,h in lock["files_sha256"].items():assert sha(ROOT/rel)==h,rel
 for folder in (NATIVE,):
  r=read(folder/"release-receipt.json")
  for rel,h in r["files_sha256"].items():assert sha(folder/rel)==h,rel
  for p,h in r.get("external_files_sha256",{}).items():assert sha(p)==h,p
 for rel,h in read(MODEL/"download-receipt.json")["files_sha256"].items():assert sha(MODEL/rel)==h,rel
 return dict(p21_locked_files=len(lock["files_sha256"]),pinned_files=len(pin["files_sha256"]),
             model_snapshot_verified=True,p128_receipt_verified=True)
def verify_data():
 m=read(BASE/"data/manifest.json")
 assert m["status"]=="PASS"
 for rel,h in m["files_sha256"].items():assert sha(BASE/"data"/rel)==h,rel
 assert m["protocol_sha256"]==sha(BASE/"protocol.json")
 for rel,h in m["preparation_sources"].items():assert sha(BASE/rel)==h,rel
 return m
def identity():return dict(sources=source_hashes(),data_manifest=sha(BASE/"data/manifest.json"),
                           external=sha(BASE/"external-sources.json"))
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
 path=EXP/"completion-controller-v1/worker.lock"
 # Shared historical lock exists; do not edit controller configuration.
 assert path.exists(),str(path)
 f=path.open("r+b");f.seek(0)
 try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
 except OSError:f.close();raise RuntimeError("Another experiment owns worker.lock")
 try:yield
 finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1);f.close()
def ensure_training_request():
 token=os.environ.get("P131_TRAIN_REQUEST")
 p=BASE/"controls/training-request.json"
 assert token and p.exists(),"Training requires explicit BASLAT.cmd --train; checks cannot train."
 r=read(p);assert r["nonce"]==token and r["identity"]==identity(),"Training request identity differs"
def versions():
 import torch,transformers,peft
 v=dict(torch=torch.__version__,transformers=transformers.__version__,peft=peft.__version__)
 assert v==dict(torch="2.10.0+cu128",transformers="4.57.6",peft="0.18.1"),v
 return v
