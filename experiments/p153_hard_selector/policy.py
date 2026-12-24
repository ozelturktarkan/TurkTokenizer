"""Pure scope/split policy; no training labels enter runtime scoring."""
from experiments.p152_context_selector.encoding import byte_ids, path_ids


def in_scope(words, keys, config):
    return bool(words and 2 <= len(keys) <= config['max_candidates'] and
                len(words) <= config['max_context_words'] and
                all(len(byte_ids(w)) <= config['max_word_bytes'] for w in words) and
                all(len(path_ids(k)) <= config['max_path_bytes'] for k in keys))


def shared_contexts(groups):
    seen = {}
    for role, signatures in groups.items():
        for sig in signatures:
            seen.setdefault(sig, set()).add(role)
    return {sig for sig, roles in seen.items() if len(roles) > 1}


def pure_checks(config):
    from experiments.p152_context_selector.encoding import pure_checks as old_checks
    old_checks()
    a = '["ev","NOUN",[],"NOUN"]'
    b = '["ev","NOUN",[["POSS_3_SING","-"]],"NOUN"]'
    assert in_scope(['evi'], [a, b], config)
    assert not in_scope(['ev'] * (config['max_context_words']+1), [a, b], config)
    assert not in_scope(['evi'], [a], config)
    assert shared_contexts({'train': {'a','b'}, 'fit': {'b','c'}, 'eval': {'d'}}) == {'b'}
    assert config['batch_size'] > config['hard_per_batch'] > 0
    assert config['steps'] == 128 and config['wall_seconds'] <= 900

