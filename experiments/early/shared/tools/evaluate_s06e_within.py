"""Separate R2 full evaluation; never overwrite R1 or the control."""
import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import sha, save_json
from runtime_s06e_within import make_runtime
from evaluate_s06 import evaluate

if __name__ == '__main__':
    root = ROOT/'results_s06e_ua_hizalama'
    frozen = json.loads((root/'r2/freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    assert json.loads((root/'r2/contracts.json').read_text(encoding='utf-8'))['status'] == 'PASS'
    dest = (root/'within_path').resolve()
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError('Refusing to overwrite R2 evaluation')
    evaluate('within_path', directory='../results_s06e_ua_hizalama/within_path', factory=make_runtime, extra_sources=list(frozen))
    receipts = {}
    for name in ['context-runtime-decisions.jsonl', 'calib.json', 'check.json', 'reserve.json']:
        path = (dest/name).resolve()
        assert path.parent == dest
        digest = sha(path)
        compressed = path.with_name(path.name+'.gz')
        with path.open('rb') as source, gzip.open(compressed, 'wb', compresslevel=6) as target:
            shutil.copyfileobj(source, target)
        with gzip.open(compressed, 'rb') as source:
            assert hashlib.file_digest(source, 'sha256').hexdigest() == digest
        receipts[name] = {'decoded_sha256': digest, 'gzip_sha256': sha(compressed)}
        path.unlink()
    save_json(dest/'compression-receipts.json', receipts)
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    print('R2 compression and frozen sources verified', flush=True)
