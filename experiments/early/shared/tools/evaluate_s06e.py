"""Fixed S06E arm; unchanged evaluation and losslessly compressed outputs."""
import argparse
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
from runtime_s06e_ua_hizalama import make_runtime
from evaluate_s06 import evaluate


def main(arm):
    root = ROOT / 'results_s06e_ua_hizalama'
    frozen = json.loads((root/'freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n, h in frozen.items())
    contracts = json.loads((root/'contracts/summary.json').read_text(encoding='utf-8'))
    assert contracts['status'] == 'PASS' and contracts['cached_MAIN_docs_replayed'] == 96
    dest = (root/arm).resolve()
    if dest.exists() and any(dest.iterdir()):
        raise RuntimeError('Refusing to overwrite S06E results')
    evaluate(arm, directory='../results_s06e_ua_hizalama/'+arm, factory=make_runtime, extra_sources=list(frozen))
    receipts = {}
    for name in ['context-runtime-decisions.jsonl', 'calib.json', 'check.json', 'reserve.json']:
        path = (dest/name).resolve()
        assert path.parent == dest
        before = sha(path)
        compressed = path.with_name(path.name+'.gz')
        with path.open('rb') as source, gzip.open(compressed, 'wb', compresslevel=6) as target:
            shutil.copyfileobj(source, target)
        with gzip.open(compressed, 'rb') as source:
            assert hashlib.file_digest(source, 'sha256').hexdigest() == before
        receipts[name] = {'decoded_sha256': before, 'gzip_sha256': sha(compressed)}
        path.unlink()
    save_json(dest/'compression-receipts.json', receipts)
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    print(json.dumps({'arm': arm, 'compressed_output_verified': True}), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--arm', choices=['word', 'path', 'both'], required=True)
    main(p.parse_args().arm)
