from pathlib import Path
import os, sys, json, hashlib, datetime

BASE = Path(__file__).resolve().parents[1]
ROOT = Path('C:/TurkTokenizer')
P129 = BASE.parent / 'P129-20260924'
RUNTIME = BASE.parent / 'hf-runtime-v1'
MODEL = RUNTIME / 'Qwen3-0.6B-Base'
PYTHON = RUNTIME / 'venv/Scripts/python.exe'
os.environ.update(TEMP=str(BASE/'tmp'), TMP=str(BASE/'tmp'), TMPDIR=str(BASE/'tmp'),
    HF_HOME=str(RUNTIME/'hf-cache'), HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
    TOKENIZERS_PARALLELISM='false', PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1',
    OMP_NUM_THREADS='4', MKL_NUM_THREADS='4', OPENBLAS_NUM_THREADS='1',
    CUBLAS_WORKSPACE_CONFIG=':4096:8')
sys.dont_write_bytecode = True

def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def save(p, x):
    p = Path(p)
    tmp = p.with_name(p.name + '.tmp')
    with tmp.open('w', encoding='utf8') as f:
        json.dump(x, f, ensure_ascii=False, indent=2)
        f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)

def sha(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def digest(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def log(s):
    print(now(), s, flush=True)

def config():
    return read(BASE/'protocol.json')

def rows(name):
    with (BASE/'data'/(name+'.jsonl')).open(encoding='utf8') as f:
        return [json.loads(line) for line in f]

def state(phase, **kw):
    save(BASE/'STATUS.json', dict(at=now(), phase=phase, **kw))

def versions():
    import torch, transformers, peft
    assert torch.__version__ == '2.10.0+cu128'
    assert transformers.__version__ == '4.57.6' and peft.__version__ == '0.18.1'
    return dict(torch=torch.__version__, transformers=transformers.__version__, peft=peft.__version__)

def verify_receipt(directory):
    r = read(directory/'release-receipt.json')
    assert r['status'] == 'COMPLETE' and r['engineering'] == 'PASS'
    for rel, h in r['files_sha256'].items():
        assert sha(directory/rel) == h, rel
    for p, h in r.get('external_files_sha256', {}).items():
        assert sha(p) == h, p

def tensor_hash(named):
    import torch
    h = hashlib.sha256()
    for n, p in sorted(named):
        h.update(n.encode())
        h.update(str(p.dtype).encode()); h.update(str(tuple(p.shape)).encode())
        # Hash one tensor at a time; do not materialize a second complete LM.
        h.update(p.detach().contiguous().view(torch.uint8).cpu().numpy().tobytes())
    return h.hexdigest()

def verify_data():
    m = read(BASE/'data/manifest.json')
    assert m['status'] == 'PASS'
    for n, h in m['files_sha256'].items():
        assert sha(BASE/'data'/n) == h, n
    return m
