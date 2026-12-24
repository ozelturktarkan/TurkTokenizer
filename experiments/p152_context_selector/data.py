"""Read bounded samples from immutable P21 TRAIN cache, never generate candidates."""
from collections import Counter
import gzip
import json
import random
from experiments.p152_context_selector.encoding import byte_ids, path_ids, validate_row


def rows(path):
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        for line in stream:
            yield json.loads(line)


def prepare(root, config, progress):
    from context_p21 import source_view, signature
    from a23.runtime import P21Scorer
    folder = root/'results_architecture_p21'
    plan = json.loads((folder/'document-plan.json').read_text(encoding='utf8'))
    excluded = set(plan['excluded_external_context_signatures']) | set(plan['excluded_cross_inner_context_signatures'])
    count = Counter()
    rng = random.Random(config['seed'])
    pool = []
    for row in rows(folder/'native-trained/example-metadata.jsonl.gz'):
        count['metadata_rows'] += 1
        if row['inner_group'] != 0:
            count['not_ranker_fit'] += 1
            continue
        if row['context_signature'] in excluded:
            raise ValueError('P152_EXCLUDED_CONTEXT_IN_FIT')
        if plan['documents'][row['document']] != 0:
            raise ValueError('P152_DOCUMENT_ROLE_MISMATCH')
        # No candidate is removed: limits discard an entire profiling example.
        if len(row['keys']) > config['max_candidates']:
            count['whole_example_skipped_candidate_limit'] += 1
            continue
        if max(len(path_ids(k)) for k in row['keys']) > config['max_path_bytes']:
            count['whole_example_skipped_path_limit'] += 1
            continue
        count['eligible_before_context_limits'] += 1
        n = count['eligible_before_context_limits']
        if len(pool) < config['sample_pool']:
            pool.append(row)
        else:
            j = rng.randrange(n)
            if j < len(pool):
                pool[j] = row
    progress('raw_context_lookup', **dict(count))
    wanted = {r['id'] for r in pool}
    contexts = {}
    for sentence in rows(root/'results_architecture_p15/repaired-train.jsonl.gz'):
        if sentence['id'] in wanted:
            # The export supplies raw text only. P21 metadata is the sole target authority.
            ctx, _, _ = source_view([{'raw': t['raw']} for t in sentence['tokens']])
            contexts[sentence['id']] = (ctx, sentence['document'])
            if len(contexts) == len(wanted):
                break
    if set(contexts) != wanted:
        raise ValueError('P152_MISSING_TRAIN_CONTEXT')
    rng.shuffle(pool)
    chosen = []
    for row in pool:
        validate_row(row)
        ctx, document = contexts[row['id']]
        unit = ctx.units[row['unit']]
        words = list(ctx.words(unit))
        if (document != row['document'] or signature(ctx) != row['context_signature'] or
                unit.index != row['context_index'] or words[unit.index] != row['raw']):
            raise ValueError('P152_CACHED_CONTEXT_MISMATCH')
        if len(words) > config['max_context_words'] or max(len(byte_ids(w)) for w in words) > config['max_word_bytes']:
            count['sample_pool_skipped_context_limit'] += 1
            continue
        chosen.append({**row, 'words': words, 'index': unit.index})
        if len(chosen) == config['examples']:
            break
    if len(chosen) != config['examples']:
        raise ValueError('P152_NOT_ENOUGH_BOUNDED_EXAMPLES')
    progress('p21_cached_candidate_scores', examples=len(chosen))
    baseline = P21Scorer()
    for i, row in enumerate(chosen):
        scores = baseline.score(tuple(row['words']), row['index'], tuple(row['keys']))
        scores.validate(len(row['keys']))
        row['base_total'] = list(scores.total)
        if (i+1) % 32 == 0:
            progress('p21_cached_candidate_scores', done=i+1, total=len(chosen))
    count['profile_examples'] = len(chosen)
    count['profile_documents'] = len({r['document'] for r in chosen})
    count['profile_candidates'] = sum(len(r['keys']) for r in chosen)
    return chosen, dict(count), baseline

