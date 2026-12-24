"""Fixed R3 scorers, additive lexical inventory, unchanged reference matchers."""
import collections
import gzip
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import bootstrap
from bootstrap import UPSTREAM
from common import save_json, score_references, sha
from s06e_r5 import make_runtime
from analyzer_s05 import S05Analyzer
from measurement_v2 import context, transfer, rows, guards, emit
from report_s05six import read
from diagnostics import graph_and_factor_gold
from measurement_audit import exact_graph, sentence_accuracy
from validate_s06 import verify_objective, fixture_results
from validate_s06e_r5 import preserved
from routing_s06e_r5 import Routing, gold_pairs
import evaluate_global as eg

DEST = ROOT / 'results_s06e_r5/lexical'


def compress(path):
    path = path.resolve()
    assert path.parent == DEST.resolve()
    digest = sha(path)
    target = path.with_name(path.name + '.gz')
    if target.exists(): raise RuntimeError('Refusing to overwrite compressed output')
    with path.open('rb') as src, gzip.open(target, 'wb', compresslevel=6) as dst:
        shutil.copyfileobj(src, dst)
    with gzip.open(target, 'rb') as src:
        assert hashlib.file_digest(src, 'sha256').hexdigest() == digest
    path.unlink()
    return {'decoded_sha256': digest, 'gzip_sha256': sha(target)}


def main():
    started = time.monotonic()
    if DEST.exists(): raise RuntimeError('Refusing to overwrite R5 evaluation')
    assert read(ROOT / 'results_s06e_r5/contracts.json')['status'] == 'PASS'
    frozen = read(ROOT / 'results_s06e_r5/historical-freeze.json')
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    sources = ['analyzer_s06e_r5.py', 's06e_r5.py', 's06e_r5bpe.py', 'S06E-R5-protokol.json',
        'data/s06e-r5/lexical-readings.json', 'models/s06e-r5/roots.json', 'models/s06e-r5/bundle.json',
        'tools/prepare_s06e_r5.py', 'tools/validate_s06e_r5.py', 'tools/evaluate_s06e_r5.py', 'tools/routing_s06e_r5.py']
    protected = {n: sha(ROOT / n) for n in sources}; DEST.mkdir()
    save_json(DEST / 'pre-evaluation-freeze.json', protected)
    rt = make_runtime(); routing = Routing(); receipts = {}; audit = collections.Counter()
    result = {'status': 'STARTED', 'arm': 'lexical', 'new_unseen_test': False,
              'new_training': False, 'source_hashes': protected}
    emit({'stage': 'MAIN'})
    ctx, outputs = context(rt, DEST, S05Analyzer())
    docs = {r['id']: r for r in rows(UPSTREAM / 'base/evaluation/context-corpus.jsonl')}
    with gzip.open(ROOT / 'results_s06e_r3/matched/context-runtime-decisions.jsonl.gz', 'rt', encoding='utf-8') as src:
        for before, after in zip((json.loads(line) for line in src if line.strip()), outputs, strict=True):
            k, a = preserved(before, after); audit.update(preserved_candidates=k, added_candidates=a, documents=1)
            assert before['document_id'] == after['document_id']
            doc = docs[after['document_id']]; spans = {(t['start'], t['end']): t for t in after['tokens']}
            pairs = [(g, spans.get((g['document_start'], g['document_end'])))
                     for s in doc['sentences'] for g in s['tokens'] if g['upos'] != 'PUNCT']
            routing.score('MAIN', after, pairs, doc['id'])
    del outputs
    receipts['context-runtime-decisions.jsonl'] = compress(DEST / 'context-runtime-decisions.jsonl')
    result['context'] = ctx
    emit({'stage': 'MAIN_DONE', 'counts': ctx['counts']})
    tr, trrows = transfer(rt); save_json(DEST / 'transfer-results.json', {'summary': tr, 'rows': trrows})
    probes = eg.probes(rt); save_json(DEST / 'observed48.json', probes)
    result.update(observed64=tr, observed48=probes['suite_counts'])
    for pool in ['calib', 'check']:
        emit({'stage': pool.upper()})
        refs = read(UPSTREAM / f'training/{pool}256.json')
        scored = score_references(rt, refs, True)
        baseline = read(ROOT / f'results_s06e_r3/matched/{pool}.json')
        for ref, before, after in zip(refs, baseline['outputs'], scored['outputs'], strict=True):
            k, a = preserved(before, after); audit.update(preserved_candidates=k, added_candidates=a, documents=1)
            assert before['sentence_id'] == after['sentence_id'] == ref['id']
            eg.validate_graph(after); routing.score(pool.upper(), after, gold_pairs(ref, after), ref['id'])
        del baseline
        if pool == 'check':
            result['independent_check_objective_blocks'] = sum(verify_objective(rt.context_selector, o) for o in scored['outputs'])
        result[pool] = scored['counts']
        result[pool + '_graph'] = {**graph_and_factor_gold(refs, scored['outputs']), **exact_graph(refs, scored['outputs'])}
        if pool == 'check': result['check_sentences'] = sentence_accuracy(refs, scored['outputs'])
        save_json(DEST / f'{pool}.json', scored)
        del scored
        receipts[pool + '.json'] = compress(DEST / f'{pool}.json')
        save_json(DEST / 'summary.json', result); emit({'stage': pool.upper() + '_DONE', 'counts': result[pool]})
    emit({'stage': 'RESERVE'})
    refs = iter(read(UPSTREAM / 'base/evaluation/imst-reserve128.json')['rows'])
    from runtime_s05 import S05Runtime
    raw_old = S05Runtime(False)
    with gzip.open(DEST / 'reserve-runtime.jsonl.gz', 'wt', encoding='utf-8', compresslevel=6) as sink:
        class Capture:
            def analyze_sentence(self, text):
                ref = next(refs); assert ref['text'] == text
                out = rt.analyze_sentence(text)
                k, a = preserved(raw_old.analyze_sentence(text), out)
                audit.update(preserved_candidates=k, added_candidates=a, documents=1)
                routing.score('RESERVE', out, gold_pairs(ref, out), ref['id'])
                sink.write(json.dumps({'sentence_id': ref['id'], **out}, ensure_ascii=False) + '\n')
                return out
        reserve = eg.reserve(Capture())
    assert next(refs, None) is None
    save_json(DEST / 'reserve.json', reserve); result['reserve'] = reserve['counts']
    fixtures = fixture_results(rt); save_json(DEST / 'fixtures.json', fixtures)
    result['fixtures'] = {k: v for k, v in fixtures.items() if k != 'rows'}
    for name, path in [('R3', 'results_s06e_r3/matched'), ('S05', 'results_s05/suffix-e1')]:
        result['guards_vs_' + name] = guards(result, read(ROOT / path / 'summary.json'))
    routing.finish(DEST)
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    assert all(sha(ROOT / n) == h for n, h in protected.items())
    assert audit['documents'] == 736
    result.update(status='COMPLETE', candidate_audit=dict(audit), original_candidates_preserved=True,
        historical_files_unchanged=len(frozen), seconds=round(time.monotonic() - started, 2))
    save_json(DEST / 'compression-receipts.json', receipts)
    save_json(DEST / 'summary.json', result)
    emit({'stage': 'DONE', 'seconds': result['seconds'], 'candidate_audit': audit,
          'failed_R3_guards': [k for k, v in result['guards_vs_R3'].items() if not v]})


if __name__ == '__main__': main()
