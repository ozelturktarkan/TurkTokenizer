"""Independent schema, exact-DP, model-bundle and full MAIN replay contracts."""
import collections
import copy
import gzip
import itertools
import json
import math
import random
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bootstrap
from common import Runtime, save_json, sha
from analysis_schema_s06e import signature, training_signature, canonical_analysis, verify_bundle, path_key
from r5.ngram import signature as legacy_signature
from r5.sequence import decode, BOS, EOS
from runtime_s06e_ua_hizalama import make_runtime
from runtime_s05_ua_alignment import make_runtime as parent_runtime
from context_s06e import ARMS, component_gate
from fit_ngram import read_conllu
from validate_s06 import verify_objective
from validate_s05_ablation import agreement_diagnostic
from validate_s05six import diagnostic
from diagnose_s05e_remaining import stream
import evaluate_global as eg

DEST = ROOT / 'results_s06e_ua_hizalama'


def reject(fn, expected):
    try:
        fn()
    except ValueError as e:
        assert expected in str(e), str(e)
    else:
        raise AssertionError('Expected rejection: ' + expected)


def training_counts():
    allowed = set(json.loads((ROOT / 'training/context-train-split.json').read_text(encoding='utf-8'))['fit_ids'])
    mapping = {r['sentence_id']: r for r in json.loads((ROOT / 'results_s05six/fit/MWT-projections.json').read_text(encoding='utf-8'))}
    result = {}
    n_sentences = mwt = nominal = tokens = 0
    tags_by_sentence = []
    for row in read_conllu(ROOT / 'upstream/base/data/ngram/tr_imst-ud-train.conllu'):
        if row['id'] not in allowed:
            continue
        changes = {int(t['source_range'].split('-')[0]) - 1: t for t in mapping.get(row['id'], {}).get('targets', [])}
        i = 0
        tags = []
        while i < len(row['tokens']):
            projected = i in changes
            token = changes[i]['gold'] if projected else row['tokens'][i]
            tags.append(training_signature(token, projected))
            mwt += projected
            nominal += projected and token['upos'] in {'ADJ', 'ADV'} and token['feats'].get('Case') == 'Nom'
            i += 2 if projected else 1
        tags_by_sentence.append(tags)
        tokens += len(tags)
        n_sentences += 1
    for index, name in enumerate(['pos', 'morph']):
        uni = collections.Counter({'<UNK>': 0, '<EOS>': 0})
        bi, tri, c1, c2 = (collections.Counter() for _ in range(4))
        for tags in tags_by_sentence:
            seq = [BOS[index], BOS[index]] + [t[index] for t in tags] + [EOS[index]]
            for i in range(2, len(seq)):
                a, b, c = seq[i-2:i+1]
                uni[c] += 1
                bi[b+'\t'+c] += 1
                tri[a+'\t'+b+'\t'+c] += 1
                c1[b] += 1
                c2[a+'\t'+b] += 1
        result[name] = {'unigram': dict(uni), 'bigram': dict(bi), 'trigram': dict(tri),
                        'context1': dict(c1), 'context2': dict(c2), 'total': sum(uni.values())}
    model = json.loads((ROOT / 'models/s05six/nominal-case/a-ngram.json').read_text(encoding='utf-8'))
    assert result == model['channels']
    assert n_sentences == 3278 and mwt == 406 and nominal == 134
    return {'sentences': n_sentences, 'tokens': tokens, 'MWT_projections': mwt,
            'nominal_projections': nominal, 'all_stored_ngram_counts_reproduced': True}


def brute_force():
    rng = random.Random(608)
    checked = 0
    for length in range(1, 6):
        for _ in range(5):
            domains = [[{'id': str(i)+'/'+str(k), 'tag': (str(k % 2), str(k % 2)), 'score': rng.uniform(-2, 2)}
                        for k in range(3)] for i in range(length)]
            possible = [BOS, EOS, ('0', '0'), ('1', '1')]
            transitions = {p: rng.uniform(-1, 1) for p in itertools.product(possible, repeat=3)}
            transition = lambda a, b, c: transitions[(a, b, c)]
            scores = []
            for path in itertools.product(*domains):
                tags = [BOS, BOS] + [c['tag'] for c in path] + [EOS]
                value = sum(c['score'] for c in path) + sum(transition(*tags[i-2:i+1]) for i in range(2, len(tags)))
                scores.append((value, tuple(c['id'] for c in path)))
            scores.sort(key=lambda x: (-x[0], x[1]))
            found = decode(domains, transition)
            assert math.isclose(found['score'], scores[0][0], abs_tol=1e-9)
            assert found['path'] == scores[0][1]
            for i, candidates in enumerate(domains):
                for a in candidates:
                    expected = max(v for v, path in scores if path[i] == a['id'])
                    assert math.isclose(found['marginals'][i][a['id']], expected, abs_tol=1e-9)
            checked += 1
    return checked


def main():
    frozen = json.loads((DEST / 'freeze.json').read_text(encoding='utf-8'))
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    train = training_counts()
    brute = brute_force()
    bundle = verify_bundle()
    bad = copy.deepcopy(bundle)
    bad['resources']['ngram']['sha256'] = '0' * 64
    reject(lambda: verify_bundle(bad), 'MODEL_HASH_MISMATCH')
    bad = copy.deepcopy(bundle)
    bad['schema_version'] = 'unknown'
    reject(lambda: verify_bundle(bad), 'INCOMPATIBLE_MODEL_SCHEMA')
    bad = copy.deepcopy(bundle)
    bad['resources']['AB04']['adapter'] = 'RAW_UNBOUNDED_COUNTS'
    reject(lambda: verify_bundle(bad), 'INCOMPATIBLE_MODEL_ADAPTER')
    control = make_runtime('control')
    # Every cached TRAIN candidate must satisfy the same runtime contract.
    n_candidates = 0
    with gzip.open(ROOT / 'results_s05six/fit/train-candidates.jsonl.gz', 'rt', encoding='utf-8') as source:
        for line in source:
            for t in json.loads(line)['tokens']:
                for a in t['analysis']['analyses']:
                    canonical_analysis(a, control.analyzer.rows)
                    assert signature(a['output_pos'], a['features']) == legacy_signature(a['output_pos'], a['features'])
                    n_candidates += 1
    parent = parent_runtime('ngram')
    texts = ['Ben çocuğum.', 'Ben küçüğüm.', 'Sen küçüksün.', 'Senin çocuğun uyudu.',
             'Onların çocukları uyudu.', 'Güle güle geldi.', 'Türkçe-İngilizce sözlük.',
             '  I\u0307zmir’e 3,5 14.30\'da\tgit.\r\n', '', 'güle, güle 😀', 'Güle\ngüle.']
    integration = objectives = 0
    diagnostics = {}
    for arm in ARMS:
        rt = make_runtime(arm, multilevel=True)
        for text in texts:
            old = parent.analyze_sentence(text)
            out = rt.analyze_sentence(text)
            assert Runtime.reconstruct(out) == text
            assert ''.join(p['surface'] for p in out['ab04_multilevel']['pieces']) == text
            assert all(a['trace_checks']['consistent'] for t in out['ab04_multilevel']['words'] for a in t['analysis_paths'])
            for a, b in zip(old['tokens'], out['tokens'], strict=True):
                assert (a['raw'], a['start'], a['end'], a['analysis']) == (b['raw'], b['start'], b['end'], b['analysis'])
                if arm == 'control':
                    assert a['context_decision'] == b['context_decision']
            if arm == 'control':
                assert old['global_solutions'] == out['global_solutions']
            eg.validate_graph(out)
            objectives += verify_objective(rt.context_selector, out)
            for e in out['ab04_view_evidence']['tokens']:
                if 'channels' in e:
                    assert all(0 < c['gamma'] <= 1 for c in e['channels'].values())
                    recomputed = {aid: .5 * sum(e['channels'][channel]['gamma'] * v[channel] for channel in ['W', 'P'])
                                  for aid, v in e['raw_channels'].items()}
                    peak = max(recomputed.values())
                    assert all(math.isclose(v - peak, e['scores'][aid], abs_tol=1e-10) for aid, v in recomputed.items())
            integration += 1
        first = rt.analyze_sentence(texts[0])
        rt.analyze_sentence(texts[3])
        assert first == rt.analyze_sentence(texts[0])
        ag = agreement_diagnostic(rt)
        sg = diagnostic(rt)
        save_json(DEST / 'contracts' / (arm+'-agreement.json'), ag)
        save_json(DEST / 'contracts' / (arm+'-segmentation.json'), sg)
        diagnostics[arm] = {'agreement': ag['counts'], 'segmentation': {k: v for k, v in sg.items() if k != 'rows'}}
    sample = control.analyze_sentence('Benim çocuğum uyudu.')['tokens'][1]['analysis']['analyses'][0]
    broken = copy.deepcopy(sample)
    broken['realization_trace'] = []
    reject(lambda: canonical_analysis(broken, control.analyzer.rows), 'SCHEMA_PATH_LENGTH')
    broken = copy.deepcopy(sample)
    broken['cost'] = math.inf
    reject(lambda: canonical_analysis(broken, control.analyzer.rows), 'SCHEMA_NONFINITE_COST')
    # Same lemma/POS, different functional paths: lexical gate sees agreement,
    # path gate sees the measured reference preference. This is not a gold veto.
    a = {**sample, 'analysis_id': 'a', 'morpheme_ids': ['POSS_1_SING']}
    b = {**sample, 'analysis_id': 'b', 'morpheme_ids': ['COP_PRESENT', 'AGR_1_SING']}
    from analysis_schema_s06e import lemma_pos_key
    w, _ = component_gate([a,b], {'a': 1., 'b': -1.}, {'preferred_analysis': b}, {'a': 0., 'b': 4.}, lemma_pos_key)
    p, _ = component_gate([a,b], {'a': 1., 'b': -1.}, {'preferred_analysis': b}, {'a': 0., 'b': 4.}, path_key)
    assert w == 1. and math.isclose(p, .2)
    docs = replay_tokens = 0
    for old in stream(ROOT / 'results_s05_ua_alignment/ngram/context-runtime-decisions.jsonl'):
        out = control.analyze_sentence(old['raw'])
        assert json.loads(json.dumps(out['global_solutions'])) == old['global_solutions']
        for a, b in zip(old['tokens'], out['tokens'], strict=True):
            assert json.loads(json.dumps(b['context_decision'])) == a['context_decision']
            assert (a['raw'], a['start'], a['end'], a['analysis']) == (b['raw'], b['start'], b['end'], b['analysis'])
            replay_tokens += 1
        docs += 1
    assert docs == 96 and replay_tokens == 3523
    assert all(sha(ROOT / n) == h for n, h in frozen.items())
    result = {'status': 'PASS', 'training_ngram_reproduction': train, 'TRAIN_candidates_validated': n_candidates,
              'brute_force_DP_graphs': brute, 'integration_sentences': integration,
              'independent_integration_objective_blocks': objectives,
              'cached_MAIN_docs_replayed': docs, 'cached_MAIN_tokens_replayed': replay_tokens,
              'bundle_and_malformed_schema_rejections': 5, 'separate_same_lemma_path_gate': True,
              'cache_isolation': True, 'frozen_files_unchanged': True, 'diagnostics': diagnostics}
    save_json(DEST / 'contracts/summary.json', result)
    print(json.dumps(result, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
