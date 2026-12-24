"""Observable competition evidence; no labels, corpus rows or gold neighbors."""
import json
import math
from functools import lru_cache

VERSION = 'P18-OBSERVABLE-PATH-COMPETITION-1'


@lru_cache(maxsize=150000)
def identity(key):
    root, pos, events, final = json.loads(key)
    remainder = tuple(tuple(e) for e in events if not e[0].startswith(('CASE_', 'POSS_')))
    return (root, pos), (root, pos, remainder, final), any(e[1] != '-' for e in events)


def evidence(selected, scores):
    """scores maps each semantic key to (total, local, context), once per key."""
    assert selected in scores
    keys = sorted(scores); chosen = scores[selected]; others = [k for k in keys if k != selected]
    root, frame, derived = identity(selected)
    same_root = [k for k in others if identity(k)[0] == root]
    other_root = [k for k in others if identity(k)[0] != root]
    role = [k for k in others if identity(k)[1] == frame]
    def margin(group, column):
        return max(-20., min(20., chosen[column] - max(scores[k][column] for k in group))) if group else 0.
    peak = max(v[0] for v in scores.values()); ex = {k: math.exp(scores[k][0] - peak) for k in keys}
    total = sum(ex.values()); probs = {k: v/total for k, v in ex.items()}
    roots = {}
    for k, p in probs.items():
        roots[identity(k)[0]] = roots.get(identity(k)[0], 0.) + p
    def entropy(values):
        return -sum(p*math.log(max(p, 1e-300)) for p in values)
    local_top = min(keys, key=lambda k: (-scores[k][1], k))
    context_top = min(keys, key=lambda k: (-scores[k][2], k))
    f = {
        'ev_bias': 1., 'ev_local_margin': margin(others, 1), 'ev_context_margin': margin(others, 2),
        'ev_local_supports_selected': float(local_top == selected),
        'ev_context_supports_selected': float(context_top == selected),
        'ev_local_context_agree': float(local_top == context_top),
        'ev_has_role_competition': float(bool(role)), 'ev_has_other_root': float(bool(other_root)),
        'ev_root_count': math.log1p(len(roots)),
        'ev_selected_root_mass': roots[root],
        'ev_path_entropy': entropy(probs.values()) / max(1., math.log(len(keys))),
        'ev_root_entropy': entropy(roots.values()) / max(1., math.log(len(roots))),
        'ev_derivation_competition': float(bool(other_root) and (derived or any(identity(k)[2] for k in other_root))),
    }
    for name, group in [('same_root', same_root), ('other_root', other_root), ('role', role)]:
        for column, label in enumerate(['total', 'local', 'context']):
            f['ev_' + name + '_' + label + '_margin'] = margin(group, column)
    assert all(math.isfinite(v) for v in f.values())
    return {'version': VERSION, 'features': f}


def risk_features(raw, decision, frequencies):
    observed = decision.get('context_evidence')
    if not observed or observed.get('version') != VERSION:
        raise ValueError('P18_MISSING_OR_INVALID_CONTEXT_EVIDENCE')
    f = dict(observed['features']); chosen_root = identity(decision['path']['key'])[0]
    wc = frequencies['words'].get(raw, {}); roots = {}
    for key, n in wc.items():
        root = identity(key)[0]; roots[root] = roots.get(root, 0) + n
    total = sum(wc.values()); selected = roots.get(chosen_root, 0)
    rival = max((n for root, n in roots.items() if root != chosen_root), default=0)
    f.update({'ev_word_root_logcount': math.log1p(selected),
        'ev_word_root_prior_fraction': selected/total if total else 0.,
        'ev_other_root_word_prior_fraction': rival/total if total else 0.,
        'ev_root_prior_conflict': float(rival > selected)})
    return f
