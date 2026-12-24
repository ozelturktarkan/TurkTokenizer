import os,sys,json,hashlib,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
ROOT=Path("C:/TurkTokenizer")
RUNTIME=BASE.parent/"gpu-runtime-v1"
PYTHON=RUNTIME/"venv/Scripts/python.exe"
TMP=BASE/"tmp";TMP.mkdir(exist_ok=True)
os.environ.update(TEMP=str(TMP),TMP=str(TMP),TMPDIR=str(TMP),PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",OMP_NUM_THREADS="4",MKL_NUM_THREADS="4",OPENBLAS_NUM_THREADS="1",CUBLAS_WORKSPACE_CONFIG=":4096:8")
sys.dont_write_bytecode=True
# Torch dependencies from isolated runtime take priority; these add numpy/tokenizers only.
sys.path.extend([str(ROOT/".deps-s06"),str(ROOT/".deps-p56")])
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,x):
 with Path(p).open("x",encoding="utf8") as f:json.dump(x,f,ensure_ascii=False,indent=2)
def sha(p):
 with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def log(s):print(now(),s,flush=True)
