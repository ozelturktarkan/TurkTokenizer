"""Fast artificial contract checks only; no corpus scoring/model loading."""
import json
from experiments.p166_pair_local.rules import apply, possibly_active


def key(root, pos, events=None, final=None):
    return json.dumps([root, pos, events or [], final or pos], separators=(',', ':'))


def check():
    adj, noun = key('x', 'ADJ'), key('x', 'NOUN')
    vectors = ((1.0, 2.0), (3.0, 1.0), (-2.0, 1.0))
    changed, active = apply((adj, noun), *vectors)
    assert active and changed == ((3.0, 1.0), (3.0, 1.0), (0.0, 0.0))
    reverse = tuple(tuple(reversed(x)) for x in vectors)
    out, active = apply((noun, adj), *reverse)
    assert active and out == tuple(tuple(reversed(x)) for x in changed)
    # Different lexical root, inflected/derived paths, third candidate, and POS
    # shortcuts must never activate this bare exact-pair rule.
    untouched = [((adj, key('y', 'NOUN')), vectors),
                 ((key('x', 'ADJ', [['CASE_DAT', '-']]), noun), vectors),
                 ((key('x', 'NOUN', [['DERIV', 'ADJ']], 'ADJ'), noun), vectors),
                 ((adj, noun, key('x', 'PROPN')), tuple(x + (0.0,) for x in vectors)),
                 ((adj, noun), ((2.0, 1.0), vectors[1], vectors[2])),
                 ((adj, noun), ((2.0, 2.0), vectors[1], vectors[2])),
                 ((adj, noun), (vectors[0], (1.0, 1.0), vectors[2])),
                 ((adj, noun), (vectors[0], (1.0, 3.0), vectors[2])),
                 ((adj, adj), vectors), ((), ((), (), ()))]
    for keys, original in untouched:
        out, active = apply(keys, *original)
        assert not active and out == original
    # Exhaust small artificial score combinations: the log prefilter must
    # never skip an activation of the real rule (including key order/ties).
    checked = 0
    for keys in ((adj, noun), (noun, adj)):
        for a in (-1., 0., 1.):
            for b in (-1., 0., 1.):
                for c in (-1., 0., 1.):
                    for d in (-1., 0., 1.):
                        total, local = (a, b), (c, d)
                        chosen = min(range(2), key=lambda i: (-total[i], keys[i]))
                        decision = {'candidate_paths': 2, 'path': {'key': keys[chosen]},
                                    'context_evidence': {'features': {'ev_local_margin': local[chosen] - local[1-chosen]}}}
                        _, active = apply(keys, total, local, tuple(t-l for t,l in zip(total, local)))
                        assert not active or possibly_active(decision)
                        checked += 1
    return {'artificial_score_combinations': checked, 'negative_contract_cases': len(untouched),
            'model_loaded': False, 'corpus_scored': False}


if __name__ == '__main__':
    print(json.dumps(check()))
