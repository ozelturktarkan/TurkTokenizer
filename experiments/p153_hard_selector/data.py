"""Frozen matrix mining; document-disjoint fit/threshold/DEV with overlap audit."""
from collections import Counter
import gzip
import heapq
import json
import random
from experiments.p153_hard_selector.policy import shared_contexts, in_scope


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def records(path):
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        for line in stream:
            yield json.loads(line)


def split_audit(root, progress):
    from context_p21 import prepare_text, signature
    folder = root/'results_architecture_p21'
    old_gate = read(folder/'admission-model.json')
    plan = read(folder/'document-plan.json')
    docs = {'train': {d for d, group in plan['documents'].items() if group == 0},
            'fit': set(old_gate['fit_documents']), 'threshold': set(old_gate['threshold_documents'])}
    cal = list(records(folder/'calib-aligned-units.jsonl.gz'))
    dev = list(records(folder/'dev-aligned-units.jsonl.gz'))
    docs['assessment'] = {r['document'] for r in dev}
    assert {r['document'] for r in cal} == docs['fit'] | docs['threshold']
    roles = list(docs)
    for i, role in enumerate(roles):
        for other in roles[i+1:]:
            assert not docs[role] & docs[other], ('DOCUMENT_LEAK', role, other)
    signatures = {role: set() for role in docs}
    for row in records(folder/'native-trained/example-metadata.jsonl.gz'):
        if row['inner_group'] == 0:
            signatures['train'].add(row['context_signature'])
    context_cache = {}
    for row in cal+dev:
        text = row['text']
        if text not in context_cache:
            context_cache[text] = signature(prepare_text(text))
        role = 'fit' if row['document'] in docs['fit'] else 'threshold' if row['document'] in docs['threshold'] else 'assessment'
        signatures[role].add(context_cache[text])
    shared = shared_contexts(signatures)
    counts = {'calib_before': len(cal), 'dev_before': len(dev)}
    cal = [r for r in cal if context_cache[r['text']] not in shared]
    dev = [r for r in dev if context_cache[r['text']] not in shared]
    counts.update(calib_after=len(cal), dev_after=len(dev))
    assert cal and dev
    progress('split_audit_complete', **counts)
    audit = {'documents': {k: sorted(v) for k, v in docs.items()}, 'excluded_cross_role_contexts': sorted(shared),
             'row_counts': counts, 'assessment_scope': 'REUSED_DEV_NOT_INDEPENDENT_TEST',
             'baseline_note': 'P21 was previously trained on TRAIN including inner groups; only new residual is restricted to inner_group=0; DEV reused for development',
             'overlap_method': 'Exact P21 observed-context signatures across residual TRAIN, A2 fit, threshold and DEV; not a semantic near-duplicate audit'}
    return cal, dev, docs, shared, audit


def mine(root, config, shared, base, progress):
    import numpy as np
    from scipy import sparse
    from context_p21 import source_view, signature
    from experiments.p152_context_selector.encoding import path_ids, validate_row
    folder = root/'results_architecture_p21'
    progress('load_frozen_sparse_matrix')
    matrix = sparse.load_npz(folder/'native-trained/matrix-split.npz')
    weights = np.load(folder/'native-trained/model/weights.npy', allow_pickle=False)
    proxy = np.asarray(matrix @ weights).ravel()
    assert np.isfinite(proxy).all()
    del matrix, weights
    labels = np.load(folder/'native-trained/training-labels.npz', allow_pickle=False)
    starts, good, groups = labels['starts'], labels['good'], labels['inner_group']
    ends = np.r_[starts[1:], len(good)]
    rng = random.Random(config['seed'])
    heap, ordinary = [], []
    counts = Counter()
    plan = read(folder/'document-plan.json')
    blocked = shared | set(plan['excluded_external_context_signatures']) | set(plan['excluded_cross_inner_context_signatures'])
    progress('mine_hard_train_only')
    for n, row in enumerate(records(folder/'native-trained/example-metadata.jsonl.gz')):
        counts['metadata_rows'] += 1
        assert row['inner_group'] == int(groups[n])
        if row['inner_group'] != 0 or row['context_signature'] in blocked:
            continue
        a, b = int(starts[n]), int(ends[n])
        keys = row['keys']
        assert len(keys) == b-a and good[a:b].tolist() == [k == row['gold_key'] for k in keys]
        if len(keys) > config['max_candidates'] or max(len(path_ids(k)) for k in keys) > config['max_path_bytes']:
            counts['whole_examples_skipped_path_limits'] += 1
            continue
        target = keys.index(row['gold_key'])
        scores = proxy[a:b]
        gap = float(scores[target] - max(v for j, v in enumerate(scores) if j != target))
        row['mining_proxy_gold_gap'] = gap
        counts['eligible'] += 1
        counts['proxy_wrong_or_tied'] += gap <= 0
        entry = (-gap, n, row)
        if len(heap) < config['hard_pool']:
            heapq.heappush(heap, entry)
        elif entry > heap[0]:
            heapq.heapreplace(heap, entry)
        if len(ordinary) < config['ordinary_pool']:
            ordinary.append(row)
        else:
            j = rng.randrange(counts['eligible'])
            if j < len(ordinary):
                ordinary[j] = row
    assert counts['metadata_rows'] == len(starts)
    labels.close()
    del proxy, good, groups, starts, ends
    hard = [x[2] for x in sorted(heap, key=lambda x: (-x[0], x[1]))]
    rng.shuffle(ordinary)
    wanted = {r['id'] for r in hard+ordinary}
    contexts = {}
    progress('lookup_selected_train_context', **dict(counts))
    for sentence in records(root/'results_architecture_p15/repaired-train.jsonl.gz'):
        if sentence['id'] in wanted:
            ctx, _, _ = source_view([{'raw': t['raw']} for t in sentence['tokens']])
            contexts[sentence['id']] = (ctx, sentence['document'])
            if len(contexts) == len(wanted):
                break
    assert set(contexts) == wanted
    selected, seen = [], set()
    for pool, number, kind in [(hard, config['hard_examples'], 'hard'), (ordinary, config['ordinary_examples'], 'ordinary')]:
        accepted = 0
        for row in pool:
            uid = (row['id'], row['unit'])
            if uid in seen:
                continue
            validate_row(row)
            ctx, document = contexts[row['id']]
            unit = ctx.units[row['unit']]
            words = tuple(ctx.words(unit))
            assert document == row['document'] and signature(ctx) == row['context_signature']
            assert unit.index == row['context_index'] and words[unit.index] == row['raw']
            if not in_scope(words, row['keys'], config):
                counts['pool_context_limit_skips'] += 1
                continue
            scores = base.score(words, unit.index, tuple(row['keys']))
            target = row['keys'].index(row['gold_key'])
            exact_gap = scores.total[target] - max(v for j, v in enumerate(scores.total) if j != target)
            selected.append({**row, 'words': words, 'index': unit.index, 'base_total': list(scores.total),
                             'stratum': kind, 'exact_gold_gap': exact_gap})
            seen.add(uid)
            accepted += 1
            if accepted == number:
                break
        if accepted != number:
            raise ValueError('P153_INSUFFICIENT_'+kind.upper()+'_SUPPORT')
    counts['selected'] = len(selected)
    counts['selected_documents'] = len({r['document'] for r in selected})
    report = {'counts': dict(counts), 'mining': 'Full frozen matrix scores are priority proxy; exact P21 scorer recomputed for every selected row',
              'strata': {kind: {'count': sum(r['stratum'] == kind for r in selected),
                  'exact_gold_gaps': [r['exact_gold_gap'] for r in selected if r['stratum'] == kind],
                  'p21_reference_mismatches': sum(r['keys'][max(range(len(r['keys'])), key=lambda j:r['base_total'][j])] != r['gold_key'] for r in selected if r['stratum'] == kind)}
                  for kind in ['hard', 'ordinary']}}
    return selected, report
