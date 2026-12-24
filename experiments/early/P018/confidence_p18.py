"""Risk estimation for the actual P18 native path pipeline, not source lattices."""
import json
import math
from pathlib import Path

import bootstrap
from morphology_p18 import VERSION as PATH_VERSION

VERSION = 'P18-NATIVE-PATH-RISK-1'

from confidence_p17 import risk_features as baseline_features
from context_evidence_p18 import risk_features as evidence_features


def gate_features(raw, decision, frequencies, mode):
    if mode == 'baseline':
        return baseline_features(raw, decision, frequencies)
    if mode == 'evidence':
        extra = evidence_features(raw, decision, frequencies)
        extra.pop('ev_bias')
        return baseline_features(raw, decision, frequencies) | extra
    if mode == 'anchored_evidence':
        return evidence_features(raw, decision, frequencies)
    raise ValueError('P18_UNKNOWN_GATE_MODE')


def model_logit(raw, decision, frequencies, model):
    fs = gate_features(raw, decision, frequencies, model['mode'])
    z = sum(w * (fs.get(k, 0.) - mean) / scale for k, w, mean, scale in
            zip(model['keys'], model['weights'], model['means'], model['scales']))
    if model['mode'] == 'anchored_evidence':
        z += model_logit(raw, decision, frequencies, model['anchor'])
    return z


class Gate:
    def __init__(self, path=None):
        from training_controls.architecture_p18.corpus import RESULTS, digest
        self.path = Path(path or RESULTS / 'admission-model.json')
        self.model = json.loads(self.path.read_text(encoding='utf-8'))
        if self.model['version'] != VERSION or self.model['path_version'] != PATH_VERSION:
            raise ValueError('P18_GATE_SCHEMA')
        for name, sha in self.model['source_sha256'].items():
            if digest(bootstrap.ROOT / name) != sha: raise ValueError('P18_GATE_SOURCE_CHANGED:' + name)
        for name, sha in self.model['artifact_sha256'].items():
            if digest(bootstrap.ROOT / name) != sha: raise ValueError('P18_GATE_ARTIFACT_CHANGED:' + name)
        self.frequencies = json.loads((RESULTS / 'frequency-baseline.json').read_text(encoding='utf-8'))

    def score(self, raw, decision):
        z = model_logit(raw, decision, self.frequencies, self.model)
        return 1. / (1. + math.exp(-max(-60., min(60., z))))

    def decide(self, raw, decision, search_complete, can_encode):
        if decision is None: return {'accepted': False, 'reason': 'NO_SUPPORTED_PATH', 'risk_score': None, 'calibrated_probability': None}
        if not search_complete: return {'accepted': False, 'reason': 'INCOMPLETE_SEARCH', 'risk_score': None, 'calibrated_probability': None}
        if not can_encode: return {'accepted': False, 'reason': 'MORPH_VOCAB_MISS', 'risk_score': None, 'calibrated_probability': None}
        safety=decision.get('known_name_ambiguity')
        if safety is None or safety.get('veto'):
            return {'accepted':False,'reason':'P18_MISSING_NAME_CHECK' if safety is None else 'P18_KNOWN_NAME_ROOT_AMBIGUITY',
                    'risk_score':None,'calibrated_probability':None}
        if self.model['mode'] != 'baseline' and not decision.get('context_evidence'):
            return {'accepted': False, 'reason': 'P18_MISSING_CONTEXT_EVIDENCE', 'risk_score': None, 'calibrated_probability': None}
        p = self.score(raw, decision); threshold = self.model['threshold']
        accepted = threshold is not None and p >= threshold
        return {'accepted': accepted, 'reason': 'P18_ESTIMATED_PATH_RISK' if accepted else 'P18_LOW_PATH_CONFIDENCE',
                'risk_score': p, 'calibrated_probability': None, 'threshold': threshold,
                'score_target': 'SEMI_AUTOMATIC_CANONICAL_FUNCTIONAL_PATH_AGREEMENT'}
