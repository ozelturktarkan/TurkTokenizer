"""Freeze R3 and historical R2 delivery before any R3 evaluation."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import sha, save_json

if __name__ == '__main__':
    dest = ROOT/'results_s06e_r3/freeze.json'
    if dest.exists():
        raise RuntimeError('R3 already frozen')
    old = json.loads((ROOT/'results_s06e_ua_hizalama/r2/freeze.json').read_text(encoding='utf-8'))
    delivery = json.loads((ROOT/'results_s06e_ua_hizalama/delivery-manifest.json').read_text(encoding='utf-8'))
    old.update(delivery['files'])
    assert all(sha(ROOT/n) == h for n,h in old.items())
    names = ['agreement_s06e_r3.py','planner_s06e_r3.py','context_s06e_r3.py','s06e_r3.py',
        'tools/build_s06e_r3_planner.py','tools/prepare_s06e_r3.py','tools/validate_s06e_r3.py',
        'tools/evaluate_s06e_r3.py','tools/diagnose_s06e_r3.py','S06E-UA-Hizalama-R3-protokol.json',
        'results_s06e_ua_hizalama/delivery-manifest.json']
    names += [p.relative_to(ROOT).as_posix() for p in (ROOT/'results_s06e_ua_hizalama/within_path').iterdir() if p.is_file()]
    old.update({n:sha(ROOT/n) for n in names})
    save_json(dest, old)
    print(json.dumps({'frozen_files':len(old)}), flush=True)
