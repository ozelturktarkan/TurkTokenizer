"""Experimental four-parameter A2 calibration bound to the unchanged P21 A3."""
import math
from stable_p21 import ROOT, digest, verify_lock
from a23.runtime import P21Scorer, BoundGate
from confidence_p21 import Gate as BaseGate, model_logit


def features(logit, raw, decision, frequencies):
    return (max(-12., min(12., float(logit))), 1.,
        float(not frequencies['words'].get(raw)), float(decision['candidate_paths'] == 1))


def probability(values, weights):
    z = sum(v*w for v, w in zip(values, weights))
    return 1./(1.+math.exp(-max(-60., min(60., z))))


class Gate:
    def __init__(self, path=None):
        import json
        lock = verify_lock()
        self.path = path or ROOT/'results_architecture_p25/model.json'
        self.model = json.loads(self.path.read_text(encoding='utf8'))
        if self.model['version'] != 'P25-P21-A2-GROUP-CALIBRATION-1':
            raise ValueError('P25_MODEL_SCHEMA')
        if self.model['a1_contract_id'] != lock['a1_contract_id']:
            raise ValueError('P25_A1_CONTRACT_MISMATCH')
        for name, sha in self.model['dependencies_sha256'].items():
            if digest(ROOT/name) != sha: raise ValueError('P25_DEPENDENCY_CHANGED:'+name)
        self.base = BaseGate()

    def score(self, raw, decision):
        z = model_logit(raw, decision, self.base.frequencies, self.base.model)
        return probability(features(z, raw, decision, self.base.frequencies), self.model['weights'])

    def decide(self, raw, decision, search_complete, can_encode):
        old = self.base.decide(raw, decision, search_complete, can_encode)
        if old['risk_score'] is None: return old
        p = self.score(raw, decision)
        t = self.model['threshold']
        accept = t is not None and p >= t
        return {'accepted': accept, 'reason': 'P25_CALIBRATED_ACCEPT' if accept else 'P25_CALIBRATED_REJECT',
            'risk_score': p, 'calibrated_probability': p, 'threshold': t,
            'calibration_status': 'EXPERIMENTAL_OOF_FIT_NOT_POPULATION_GUARANTEE',
            'score_target': 'SEMI_AUTOMATIC_CANONICAL_FUNCTIONAL_PATH_AGREEMENT',
            'base_risk_score': old['risk_score']}


def load_gate(scorer=None):
    scorer = scorer or P21Scorer()
    gate = Gate()
    if scorer.model_id != gate.model['scorer_id']:
        raise ValueError('P25_SCORER_MISMATCH')
    return BoundGate(gate, scorer_id=gate.model['scorer_id'],
        a1_contract_id=gate.model['a1_contract_id'], model_id='P25:'+digest(gate.path))


def tokenizer():
    from a23.runtime import Tokenizer
    scorer = P21Scorer()
    return Tokenizer(scorer, load_gate(scorer))
