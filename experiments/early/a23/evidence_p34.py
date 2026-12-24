"""Absolute adjacent-state compatibility is an A2 side channel only."""
import json
import math
from a23.evidence_p28 import RecordingScorer, evidence_values
from a23.chain_p27 import Compatibility, marginal_messages, state
from a23.model_p27 import canonical_paths, path_safe, verify_dependencies
from stable_p21 import ROOT, digest
from context_p21 import MORPH_KINDS
from boundary_p21 import boundaries

VERSION = 'P34-ABSOLUTE-NEIGHBOR-A2-1'
FEATURES = ('roles_support', 'roles_conflict', 'absolute_left_support',
            'absolute_left_conflict', 'absolute_right_support', 'absolute_right_conflict')


def neighbor_evidence(selected, unary, states, compatibility, *, left):
    """Signed softmax-weighted compatibility, retaining unsafe candidate mass."""
    if not unary or len(unary) != len(states) or not all(math.isfinite(v) for v in unary):
        raise ValueError('P34_INVALID_NEIGHBOR_LATTICE')
    if selected is None:
        return (0.0, 0.0)
    top = max(unary); weights = [math.exp(v-top) for v in unary]
    values = [0.0 if s is None else compatibility.value(s, selected) if left else compatibility.value(selected, s) for s in states]
    if not all(math.isfinite(v) and abs(v) <= 2.0 for v in values):
        raise ValueError('P34_INVALID_COMPATIBILITY')
    value = math.fsum(w*v for w,v in zip(weights, values, strict=True)) / math.fsum(weights)
    if abs(value) > 2.0 + 1e-9:
        raise ValueError('P34_ABSOLUTE_EVIDENCE_BOUND')
    return (max(0.0, value), max(0.0, -value))


class RoleEvidence:
    def __init__(self, scorer):
        path = ROOT / 'results_architecture_p27/roles/model.json'
        self.meta = json.loads(path.read_text(encoding='utf8'))
        verify_dependencies(self.meta['dependencies_sha256'])
        if self.meta['arm'] != 'roles' or self.meta['base_scorer_id'] != scorer.model_id or self.meta['a1_contract_id'] != scorer.a1_contract_id:
            raise ValueError('P34_ROLES_BASE_MISMATCH')
        self.compatibility = Compatibility(self.meta)
        self.model_id = 'P34-EVIDENCE:' + digest(path) + ':' + digest(ROOT / 'a23/evidence_p34.py') + ':' + digest(ROOT/'a23/evidence_p28.py') + ':' + digest(ROOT/'a23/model_p27.py') + ':' + digest(ROOT / 'a23/chain_p27.py')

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
                    raise ValueError('P34_SCORE_LATTICE_MISMATCH')
                unaries.append(scores.total)
                states.append(tuple(state(k, 'roles') if path_safe(raw, paths[k], native, codec, boundary[j]['allowed']) else None for k in keys))
            messages = marginal_messages(unaries, states, self.compatibility)
            for index, keys in enumerate(key_sets):
                j, unit = locations[group_id, index]
                if unit.kind not in MORPH_KINDS:
                    continue
                decision = proposals[j]['decision']
                values = (0.0, 0.0) if decision is None else evidence_values(unaries[index], messages[index], keys.index(decision['path']['key']))
                selected = None if decision is None else states[index][keys.index(decision['path']['key'])]
                left = neighbor_evidence(selected, unaries[index-1], states[index-1], self.compatibility, left=True) if index else (0.0, 0.0)
                right = neighbor_evidence(selected, unaries[index+1], states[index+1], self.compatibility, left=False) if index+1 < len(states) else (0.0, 0.0)
                result[j] = values + left + right
        return result
