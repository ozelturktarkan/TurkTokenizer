"""Full fixed R3 arm evaluation; refuse overwrites and verify compressed outputs."""
import argparse, gzip, hashlib, json, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import sha, save_json
from s06e_r3 import make_runtime, ARMS
from evaluate_s06 import evaluate

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--arm', required=True, choices=ARMS); args = p.parse_args()
    root = ROOT/'results_s06e_r3'; frozen = json.loads((root/'freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    assert json.loads((root/'contracts/summary.json').read_text(encoding='utf-8'))['status'] == 'PASS'
    dest = (root/args.arm).resolve()
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError('Refusing to overwrite R3 evaluation')
    evaluate(args.arm, directory='../results_s06e_r3/'+args.arm, factory=make_runtime, extra_sources=list(frozen))
    receipts = {}
    for name in ['context-runtime-decisions.jsonl','calib.json','check.json','reserve.json']:
        path = (dest/name).resolve(); assert path.parent == dest
        digest = sha(path); compressed = path.with_name(path.name+'.gz')
        with path.open('rb') as src, gzip.open(compressed,'wb',compresslevel=6) as out:
            shutil.copyfileobj(src,out)
        with gzip.open(compressed,'rb') as src:
            assert hashlib.file_digest(src,'sha256').hexdigest() == digest
        receipts[name] = {'decoded_sha256':digest, 'gzip_sha256':sha(compressed)}
        path.unlink()
    save_json(dest/'compression-receipts.json', receipts)
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    print('R3 '+args.arm+' compressed and verified', flush=True)
