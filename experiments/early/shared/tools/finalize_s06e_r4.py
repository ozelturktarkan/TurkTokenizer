"""Final R4BPE receipt: codec completed, semantic 92/8 target explicitly open."""
import ast, json, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
import bootstrap
from common import save_json,sha


def main():
    dest = ROOT/'results_s06e_r4bpe'
    read = lambda p:json.loads(p.read_text(encoding='utf-8'))
    frozen = read(dest/'historical-freeze.json')
    assert all(sha(ROOT/n) == h for n,h in frozen.items())
    summary = read(dest/'routing-summary.json'); release = read(ROOT/'models/s06e-r4bpe/release.json')
    assert summary['status'] == 'COMPLETE' and read(dest/'contracts.json')['status'] == 'PASS'
    assert all(sha(ROOT/n) == h for n,h in summary['source_hashes'].items())
    assert release['evaluation_sha256'] == sha(dest/'routing-summary.json')
    assert release['report_sha256'] == sha(ROOT/'S06E-R4BPE-degerlendirmesi.md')
    assert not release['targets']['base_semantic_92_met'] and not release['production_promoted']
    code = ['bpe_s06e_r4.py','morphology_s06e_r4.py','s06e_r4bpe.py','tools/prepare_s06e_r4.py',
        'tools/validate_s06e_r4.py','tools/evaluate_s06e_r4.py','tools/report_s06e_r4.py',
        'tools/export_s06e_r4_standalone.py','tools/finalize_s06e_r4.py']
    for n in code: ast.parse((ROOT/n).read_text(encoding='utf-8'),filename=n)
    export = read(dest/'standalone-export.json'); archive = ROOT/export['archive']
    assert sha(archive) == export['archive_sha256']
    with zipfile.ZipFile(archive) as z: assert z.testzip() is None
    cli = read(ROOT/'examples/s06e-r4bpe-cli.json')
    assert cli['tokenizer_version'] == release['id'] and cli['lossless']
    assert cli['raw'] == 'Senin çocuğun uyudu.'
    files = code + ['S06E-R4BPE-protokol.json','S06E-R4BPE-degerlendirmesi.md',
        'examples/s06e-r4bpe-cli.json','examples/s06e-r4bpe-hibrit.json',export['archive']]
    for directory in [dest,ROOT/'models/s06e-r4bpe',ROOT/'dist/S06E-R4BPE-standalone-v0.1.0']:
        files += [p.relative_to(ROOT).as_posix() for p in directory.rglob('*') if p.is_file() and p.name != 'delivery-manifest.json' and '__pycache__' not in p.parts]
    receipt = {'status':'VERIFIED_EXPERIMENTAL_DELIVERY','id':release['id'],
        'codec_complete':True,'semantic_92_and_fallback_8_goal_complete':False,
        'syntax_files':len(code),'historical_files_unchanged':len(frozen),'CLI_verified':True,
        'standalone_export_verified':True,'files':{n:sha(ROOT/n) for n in sorted(set(files))}}
    save_json(dest/'delivery-manifest.json',receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k != 'files'}),flush=True)


if __name__ == '__main__': main()
