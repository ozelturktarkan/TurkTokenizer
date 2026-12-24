"""Verify serialized results and freeze the completed experimental delivery."""
import ast
import collections
import gzip
import hashlib
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from common import save_json, sha
from report_s05six import read


def main():
    dest = ROOT / 'results_s06e_r5'
    if (dest / 'delivery-manifest.json').exists(): raise RuntimeError('Refusing to overwrite delivery')
    historical = read(dest / 'historical-freeze.json')
    assert all(sha(ROOT / n) == h for n, h in historical.items())
    evaluation = read(dest / 'lexical/summary.json')
    assert evaluation['status'] == 'COMPLETE'
    assert all(sha(ROOT / n) == h for n, h in evaluation['source_hashes'].items())
    assert read(dest / 'contracts.json')['status'] == 'PASS'
    summary = read(dest / 'comparison.json')
    routing = read(dest / 'lexical/routing-summary.json')
    for policy in ['selective', 'available']:
        counters = collections.defaultdict(collections.Counter)
        for r in read(dest / f'lexical/{policy}-routing-rows.json'):
            c = counters[r['pool']]; c['gold_words'] += 1
            if r['route'] == 'UNALIGNED_REFERENCE':
                c['unaligned_words'] += 1; continue
            c['aligned_words'] += 1
            c['base_preferred_lemma_pos'] += bool(r['correct_lemma_pos'])
            c['base_preferred_original'] += bool(r['correct_original'])
            if r['route'] == 'MORPH':
                c['morph_words'] += 1
                c['morph_correct_lemma_pos'] += bool(r['correct_lemma_pos'])
                c['morph_wrong_lemma_pos'] += not r['correct_lemma_pos']
                c['morph_correct_original'] += bool(r['correct_original'])
                c['morph_wrong_original'] += not r['correct_original']
            else:
                assert r['route'] == 'BPE'
                c['bpe_words'] += 1; c['reason:' + r['reason']] += 1
                c['fallback_would_have_been_correct'] += bool(r['correct_lemma_pos'])
        counters['TOTAL'] = sum(counters.values(), collections.Counter())
        for pool, c in counters.items():
            expected = routing['counts'][policy][pool]
            assert all(expected[k] == v for k, v in c.items()), (policy, pool)
        assert counters['TOTAL']['gold_words'] == 10023
    for name, receipt in read(dest / 'lexical/compression-receipts.json').items():
        p = dest / 'lexical' / (name + '.gz')
        assert sha(p) == receipt['gzip_sha256']
        with gzip.open(p, 'rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == receipt['decoded_sha256']
    sources = [*ROOT.glob('*s06e_r5*.py'), *(ROOT / 'tools').glob('*s06e_r5*.py')]
    for p in sources: ast.parse(p.read_text(encoding='utf-8'))
    paths = sources + [ROOT / 'S06E-R5-protokol.json', ROOT / 'S06E-R5-degerlendirmesi.md',
                       ROOT / 'examples/s06e-r5bpe.json']
    for directory in [dest, ROOT / 'models/s06e-r5', ROOT / 'data/s06e-r5']:
        paths.extend(p for p in directory.rglob('*') if p.is_file())
    files = {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(set(paths))}
    result = {'status': 'VERIFIED_EXPERIMENTAL_DELIVERY', 'id': 'S06E-R5BPE-Lexical-v0.1.0',
        'development_acceptance_passed': summary['development_acceptance_passed'],
        'semantic_92_fallback_8_complete': all(summary['targets'].values()),
        'default_promoted': False, 'historical_files_unchanged': len(historical),
        'routing_rows_independently_reconciled': 20046, 'syntax_files': len(sources), 'files': files}
    save_json(dest / 'delivery-manifest.json', result)
    print({k: v for k, v in result.items() if k != 'files'}, flush=True)


if __name__ == '__main__': main()
