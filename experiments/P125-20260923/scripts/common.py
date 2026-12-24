import os,sys,json,hashlib,datetime
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
ROOT=Path('C:/TurkTokenizer')
RUNTIME=BASE.parent/'hf-runtime-v1'
PYTHON=RUNTIME/'venv/Scripts/python.exe'
MODEL=RUNTIME/'Qwen3-0.6B-Base'
TMP=BASE/'tmp';TMP.mkdir(exist_ok=True)
os.environ.update(TEMP=str(TMP),TMP=str(TMP),TMPDIR=str(TMP),PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='4',MKL_NUM_THREADS='4',OPENBLAS_NUM_THREADS='1',CUBLAS_WORKSPACE_CONFIG=':4096:8',HF_HOME=str(RUNTIME/'hf-cache'),HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
sys.dont_write_bytecode=True
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
 with Path(p).open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def log(s):print(now(),s,flush=True)
def boundary_id(tokenizer):
 config=read(MODEL/'config.json');generation=read(MODEL/'generation_config.json')
 value=config['eos_token_id']
 assert type(value)is int and config['bos_token_id']==value and generation['eos_token_id']==value and generation['bos_token_id']==value
 assert tokenizer.convert_tokens_to_ids('<|endoftext|>')==value==151643
 return value
