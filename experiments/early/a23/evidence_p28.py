"""Roles messages are A2 evidence; no A3 score or proposal is changed."""
import json
import math
from a23.runtime import P21Scorer
from a23.chain_p27 import Compatibility, marginal_messages, state, np, logsumexp
from a23.model_p27 import canonical_paths, path_safe, verify_dependencies
from stable_p21 import ROOT, digest
from context_p21 import MORPH_KINDS
from boundary_p21 import boundaries

VERSION = 'P28-FROZEN-A3-ROLES-A2-1'
FEATURES = ('roles_support', 'roles_conflict')


def evidence_values(unary, message, chosen):
    """Change in chosen-vs-rest log odds, split by sign; no lexical features."""
    if len(unary) != len(message) or not 0 <= chosen < len(unary):
        raise ValueError('P28_INVALID_EVIDENCE_INPUT')
    if not all(math.isfinite(v) for v in (*unary, *message)):
        raise ValueError('P28_NONFINITE_EVIDENCE')
    if len(unary) == 1 or max(message) == min(message):
        return (0.0, 0.0)
    rest = [j for j in range(len(unary)) if j != chosen]
    u = np.asarray(unary, dtype=np.float64); m = np.asarray(message, dtype=np.float64)
    change = float(m[chosen] - (logsumexp(u[rest] + m[rest]) - logsumexp(u[rest])))
    if abs(change) > 2.0 + 1e-9:
        raise ValueError('P28_EVIDENCE_BOUND')
    return (max(0.0, change), max(0.0, -change))


class RecordingScorer(P21Scorer):
    """Exact P21 scores, recorded after computation for an A2-only side channel."""
    def __init__(self):
        super().__init__(); self.reset()

    def reset(self):
        self.batches = {}; self.trace = []

    def score(self, words, index, keys):
        result = super().score(words, index, keys)
        self.batches[id(words), index] = (words, keys, result)
        self.trace.append((words, index, keys, result))
        return result


class RoleEvidence:
    def __init__(self, scorer):
        path = ROOT / 'results_architecture_p27/roles/model.json'
        self.meta = json.loads(path.read_text(encoding='utf8'))
        verify_dependencies(self.meta['dependencies_sha256'])
        if self.meta['arm'] != 'roles' or self.meta['base_scorer_id'] != scorer.model_id or self.meta['a1_contract_id'] != scorer.a1_contract_id:
            raise ValueError('P28_ROLES_BASE_MISMATCH')
        self.compatibility = Compatibility(self.meta)
        self.model_id = 'P28-EVIDENCE:' + digest(path) + ':' + digest(ROOT / 'a23/evidence_p28.py') + ':' + digest(ROOT / 'a23/chain_p27.py')

    def prepare(self, plan, proposals, provider, codec, batches):
        boundary = boundaries(plan); locations = {}
        for j, unit in enumerate(plan.units):
            if unit.group is not None:
                locations[unit.group, unit.index] = (j, unit)
        result = {}
        for group_id, words in enumerate(plan.groups):
            unaries = []; states = []; key_sets = []
            for index, raw in enumerate(words):
                j, unit = locations[group_id, index]
                if unit.kind not in MORPH_KINDS:
                    unaries.append((0.0,)); states.append((None,)); key_sets.append(()); continue
                native = provider.candidates(raw); paths = canonical_paths(native['paths'], codec); keys = tuple(paths)
                key_sets.append(keys)
                if not keys:
                    assert proposals[j]['decision'] is None
                    unaries.append((0.0,)); states.append((None,)); continue
                observed_words, observed_keys, scores = batches[id(words), index]
                if observed_words is not words or observed_keys != keys:
                    raise ValueError('P28_SCORE_LATTICE_MISMATCH')
                unaries.append(scores.total)
                states.append(tuple(state(k, 'roles') if path_safe(raw, paths[k], native, codec, boundary[j]['allowed']) else None for k in keys))
            messages = marginal_messages(unaries, states, self.compatibility)
            for index, keys in enumerate(key_sets):
                j, unit = locations[group_id, index]
                if unit.kind not in MORPH_KINDS:
                    continue
                decision = proposals[j]['decision']
                values = (0.0, 0.0) if decision is None else evidence_values(unaries[index], messages[index], keys.index(decision['path']['key']))
                result[j] = values
        return result
