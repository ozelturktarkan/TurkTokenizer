"""New model-internal IDs; frozen P21 canonical and physical IDs remain intact."""
from collections import Counter
import json
from experiments.p160_tiny_selector.policy import fields, family, source_consistent, shared_contexts


def in_scope(words, keys, config):
    if not (words and 2 <= len(keys) <= config['max_candidates'] and len(words) <= config['max_context_words']):
        return False
    if any(not isinstance(w, str) or not w or len(w.encode('utf8')) > config['max_word_bytes'] for w in words):
        return False
    return all(path_bounded(k, config) for k in keys)


def path_bounded(key, config):
    root, pos, chain, final = fields(key)
    return len(key.encode('utf8')) <= config['max_path_bytes'] and len(chain) <= config['max_chain_events']


def shape(word):
    if not any(c.isalnum() for c in word):
        return 0
    if word.isnumeric():
        return 1
    if word.isupper():
        return 2
    if word.istitle():
        return 3
    if word.islower():
        return 4
    return 5


def lattice(words, index, keys, provider, config, cache):
    """Only runtime words and native P21 candidates; never reference labels/scores."""
    if not in_scope(words, keys, config) or not 0 <= index < len(words):
        return None, 'TARGET_OR_SENTENCE_BOUNDS'
    context = []
    for word in words:
        if word not in cache:
            native = provider.candidates(word)
            found = tuple(sorted({p['key'] for p in native['paths']}))
            cache[word] = (found, bool(native['search_complete']))
        found, complete = cache[word]
        if not complete or len(found) > config['max_candidates'] or any(not path_bounded(k, config) for k in found):
            return None, 'CONTEXT_CANDIDATE_BOUNDS_OR_INCOMPLETE'
        context.append(found)
    if set(context[index]) != set(keys):
        raise ValueError('P162_NATIVE_TARGET_CANDIDATES_CHANGED')
    if sum(map(len, context)) > config['max_context_paths']:
        return None, 'CONTEXT_TOTAL_PATH_BOUND'
    return context, None


def vocabulary(rows, config):
    roots, events, poses = Counter(), set(), set()
    for row in rows:
        for keys in row['context_keys']:
            for key in keys:
                root, pos, chain, final = fields(key)
                roots[root] += 1
                poses.update((pos, final))
                for event, target in chain:
                    events.add(event)
                    poses.add(target)
    keep = sorted(roots, key=lambda r: (-roots[r], r))[:config['root_capacity']]
    return {'roots': {r: i+2 for i, r in enumerate(keep)},
            'events': {e: i+3 for i, e in enumerate(sorted(events))},
            'poses': {p: i+2 for i, p in enumerate(sorted(poses))},
            'special': {'PAD': 0, 'ROOT_UNK': 1, 'POS_UNK': 1, 'EMPTY_CHAIN': 1, 'EVENT_UNK': 2},
            'root_capacity': config['root_capacity'], 'roots_observed': len(roots),
            'authority': 'FIT_TRAIN_CONTEXT_CANDIDATES_ONLY; no labels used to assign IDs',
            'physical_P21_IDs_changed': False}


def target_known(keys, vocab):
    for key in keys:
        root, pos, chain, final = fields(key)
        if root not in vocab['roots'] or pos not in vocab['poses'] or final not in vocab['poses']:
            return False
        if any(e not in vocab['events'] or p not in vocab['poses'] for e, p in chain):
            return False
    return True


def encode_path(key, vocab):
    root, pos, chain, final = fields(key)
    return [vocab['roots'].get(root, 1), vocab['poses'].get(pos, 1),
            [vocab['events'].get(e, 2) for e, p in chain] or [1],
            [vocab['poses'].get(p, 1) for e, p in chain] or [0], vocab['poses'].get(final, 1)]


def encode_example(row, vocab):
    # Gold, source metadata, base score and document IDs intentionally excluded.
    return {'context_ids': [[encode_path(k, vocab) for k in keys] for keys in row['context_keys']],
            'candidate_ids': [encode_path(k, vocab) for k in row['keys']],
            'shape_ids': [shape(w) for w in row['words']], 'index': row['index']}


def parameter_count(config, vocab):
    c = config['model']
    r,e,p,h,d,s,g,j = [c[n] for n in ('root_dim','event_dim','pos_dim','chain_hidden','path_dim','shape_dim','context_hidden','joint_hidden')]
    return ((config['root_capacity']+2)*r + (len(vocab['events'])+3)*e + (len(vocab['poses'])+2)*p +
            6*h*(e+p+h+2) + (r+2*p+2*h+1)*d + 6*s + 6*g*(d+s+g+2) +
            (2*g+1)*d + (3*d+1)*j + j+1)


def pure_checks(config):
    assert (config['patience'],config['ratio_patience'],config['ratio_threshold']) == (9,3,1.5)
    assert config['wall_seconds'] is None and config['training_seconds_limit'] is None
    assert config['max_epochs'] is None and config['profile_steps'] == 0
    assert not config['production_promotion'] and not config['sealed_test_allowed']
    assert config['min_train_examples'] <= config['train_examples'] and config['batch_size'] > 0
