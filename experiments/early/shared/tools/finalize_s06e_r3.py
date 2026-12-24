"""Final local R3 delivery receipt; no historical file or model mutations."""
import ast, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import Runtime, save_json, sha
from build_s06e_r3_planner import source


def main():
    dest = ROOT/'results_s06e_r3'
    frozen = json.loads((dest/'freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    release = json.loads((ROOT/'models/s06e-r3/release.json').read_text(encoding='utf-8'))
    assert release['summary_sha256'] == sha(dest/'final-summary.json')
    assert release['protocol_sha256'] == sha(ROOT/'S06E-UA-Hizalama-R3-protokol.json')
    assert all(sha(ROOT/n) == h for n,h in release['implementation_files'].items())
    assert (ROOT/'planner_s06e_r3.py').read_text(encoding='utf-8') == source()
    code = ['agreement_s06e_r3.py','planner_s06e_r3.py','context_s06e_r3.py','s06e_r3.py',
        'tools/build_s06e_r3_planner.py','tools/prepare_s06e_r3.py','tools/validate_s06e_r3.py',
        'tools/evaluate_s06e_r3.py','tools/report_s06e_r3.py','tools/diagnose_s06e_r3.py',
        'tools/audit_s06e_r3_examples.py','tools/finalize_s06e_r3.py']
    for n in code: ast.parse((ROOT/n).read_text(encoding='utf-8'), filename=n)
    example = json.loads((ROOT/'examples/s06e-r3-bugunku.json').read_text(encoding='utf-8'))
    assert example['tokenizer_version'] == release['id']
    assert example['experiment']['arm'] == 'matched'
    assert Runtime.reconstruct(example) == 'Eski bir haritaya bakarken bugünkü yolları hemen bulamayabiliriz.'
    token = next(t for t in example['tokens'] if t['raw'] == 'bugünkü')
    assert token['context_decision']['preferred_analysis']['output_pos'] == 'ADJ'
    assert token['decision_layers']['lemma_pos']['calibrated_probability'] is None
    files = code + ['README.md','S06E-UA-Hizalama-R3-protokol.json','S06E-UA-Hizalama-R3-degerlendirmesi.md',
        'models/s06e-r3/release.json','examples/s06e-r3-bugunku.json']
    target = dest/'delivery-manifest.json'
    files += [p.relative_to(ROOT).as_posix() for p in dest.rglob('*') if p.is_file() and p != target]
    receipt = {'status':'VERIFIED','id':release['id'],'syntax_files':len(code),
        'frozen_files_unchanged':len(frozen),'CLI_example_verified':True,
        'new_training':False,'recommended_development_arm':release['recommended_development_arm'],
        'files':{n:sha(ROOT/n) for n in sorted(set(files))}}
    save_json(target,receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k != 'files'}),flush=True)


if __name__ == '__main__': main()
