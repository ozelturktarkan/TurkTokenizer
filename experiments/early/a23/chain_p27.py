"""Bounded pair potentials and exact candidate-chain marginal messages."""
import json
import math
from functools import lru_cache
from training_controls.architecture_p17.native_train import np
from scipy.special import logsumexp

VERSION = 'P27-CHAIN-MARGINALS-1'
STRENGTH = .25
CLIP = 2.0
SMOOTHING = 100.0
PRIOR = .5
ROLES = ('CASE_', 'POSS_', 'AGR_', 'TAM_', 'COP_', 'PART_', 'CONV_')


@lru_cache(maxsize=150000)
def state(key, arm):
    _, _, events, final = json.loads(key)
    if arm == 'pos':
        return final
    if arm != 'roles':
        raise ValueError('P27_UNKNOWN_ARM')
    return json.dumps([final, [e for e in events if e[0].startswith(ROLES)]], ensure_ascii=False, separators=(',', ':'))


class Compatibility:
    def __init__(self, model):
        self.left = model['left']; self.right = model['right']
        self.pairs = {a: b for a, b in model['pairs'].items()}
        self.total = model['total']
        self.vocabulary = set(model['vocabulary'])
        self.denominator = self.total + PRIOR * (len(self.vocabulary) + 1)

    @lru_cache(maxsize=100000)
    def value(self, left, right):
        if left is None or right is None:
            return 0.0
        prior = (self.right.get(right, 0) + PRIOR) / self.denominator
        conditional = (self.pairs.get(left, {}).get(right, 0) + SMOOTHING * prior) / (self.left.get(left, 0) + SMOOTHING)
        return max(-CLIP, min(CLIP, math.log(conditional / prior)))


def marginal_messages(unaries, states, compatibility, strength=STRENGTH):
    if not unaries:
        return []
    if len(unaries) != len(states):
        raise ValueError('P27_CHAIN_LENGTH')
    unary = [np.asarray(u, dtype=np.float64) for u in unaries]
    if any(u.ndim != 1 or not len(u) or len(u) != len(s) or not np.isfinite(u).all() for u, s in zip(unary, states)):
        raise ValueError('P27_CHAIN_INVALID_UNARIES')
    edges = [strength * np.asarray([[compatibility.value(a, b) for b in right] for a in left])
             for left, right in zip(states[:-1], states[1:])]
    alpha = [np.zeros_like(unary[0])]
    for i, edge in enumerate(edges):
        message = logsumexp((unary[i] + alpha[-1])[:, None] + edge, axis=0)
        alpha.append(message - message.max())
    beta = [None] * len(unary); beta[-1] = np.zeros_like(unary[-1])
    for i in range(len(unary) - 2, -1, -1):
        message = logsumexp(edges[i] + (unary[i + 1] + beta[i + 1])[None, :], axis=1)
        beta[i] = message - message.max()
    output = []
    for a, b in zip(alpha, beta):
        delta = a + b; delta -= delta.max()
        if np.ptp(delta) > 4 * CLIP * strength + 1e-9:
            raise ValueError('P27_MESSAGE_BOUND')
        output.append(tuple(map(float, delta)))
    return output
