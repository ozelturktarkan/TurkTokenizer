"""Risk estimation for the actual P13 native path pipeline, not source lattices."""
import json
import math
from pathlib import Path

import bootstrap
from morphology_p13 import VERSION as PATH_VERSION

VERSION = 'P13W-NATIVE-PATH-RISK-1'


def risk_features(raw, decision, frequencies):
    p = decision['path']; n = decision['candidate_paths']; prob = decision['model_probability']
    margin = decision['margin']; mids = [e[0] for e in p['events']]
    wc = frequencies['words'].get(raw, {})
    total = sum(wc.values()); chosen_count = wc.get(p['key'], 0)
    f = {'bias': 1., 'log_candidates': math.log1p(n), 'unique_path': float(n == 1),
         'probability': prob, 'logit': math.log(max(prob, 1e-6) / max(1-prob, 1e-6)),
         'margin': min(margin, 20.) if margin is not None else 0.,
         'word_train_logcount': math.log1p(total), 'path_train_logcount': math.log1p(chosen_count),
         'word_prior_fraction': chosen_count / total if total else 0.,
         'global_path_logcount': math.log1p(frequencies['paths'].get(p['key'], 0)),
         'root_surface_ratio': len(p['root']) / max(1, len(raw)),
         'events': float(len(mids)), 'capitalized': float(raw[:1].isupper()),
         'allcaps': float(raw.isupper()), 'apostrophe': float(any(c in raw for c in "'’")),
         'compound': float(bool(p.get('lexical_structure'))),
         'name_reading': float(bool(p.get('name_reading_provenance'))),
         'inflected_title': float(p.get('name_reading_provenance',{}).get('kind')=='INFLECTED_TITLE'),
         'RP=' + p['root_pos']: 1., 'FP=' + p['final_pos']: 1.}
    for prefix in ('POSS_', 'CASE_', 'COP_', 'PART_', 'CONV_', 'VOICE_', 'TAM_'):
        f['HAS=' + prefix] = float(any(m.startswith(prefix) for m in mids))
    return f


class Gate:
    def __init__(self, path=None):
        from training_controls.architecture_p13w.corpus import RESULTS, digest
        self.path = Path(path or RESULTS / 'admission-model.json')
        self.model = json.loads(self.path.read_text(encoding='utf-8'))
        if self.model['version'] != VERSION or self.model['path_version'] != PATH_VERSION:
            raise ValueError('P13_GATE_SCHEMA')
        for name, sha in self.model['source_sha256'].items():
            if digest(bootstrap.ROOT / name) != sha: raise ValueError('P13_GATE_SOURCE_CHANGED:' + name)
        for name, sha in self.model['artifact_sha256'].items():
            if digest(bootstrap.ROOT / name) != sha: raise ValueError('P13_GATE_ARTIFACT_CHANGED:' + name)
        self.frequencies = json.loads((RESULTS / 'frequency-baseline.json').read_text(encoding='utf-8'))

    def score(self, raw, decision):
        fs = risk_features(raw, decision, self.frequencies)
        z = sum(w * (fs.get(k, 0.) - mean) / scale for k, w, mean, scale in
                zip(self.model['keys'], self.model['weights'], self.model['means'], self.model['scales']))
        return 1. / (1. + math.exp(-max(-60., min(60., z))))

    def decide(self, raw, decision, search_complete, can_encode):
        if decision is None: return {'accepted': False, 'reason': 'NO_SUPPORTED_PATH', 'risk_score': None, 'calibrated_probability': None}
        if not search_complete: return {'accepted': False, 'reason': 'INCOMPLETE_SEARCH', 'risk_score': None, 'calibrated_probability': None}
        if not can_encode: return {'accepted': False, 'reason': 'MORPH_VOCAB_MISS', 'risk_score': None, 'calibrated_probability': None}
        safety=decision.get('known_name_ambiguity')
        if safety is None or safety.get('veto'):
            return {'accepted':False,'reason':'P13_MISSING_NAME_CHECK' if safety is None else 'P13_KNOWN_NAME_ROOT_AMBIGUITY',
                    'risk_score':None,'calibrated_probability':None}
        p = self.score(raw, decision); threshold = self.model['threshold']
        accepted = threshold is not None and p >= threshold
        return {'accepted': accepted, 'reason': 'P13_ESTIMATED_PATH_RISK' if accepted else 'P13_LOW_PATH_CONFIDENCE',
                'risk_score': p, 'calibrated_probability': None, 'threshold': threshold,
                'score_target': 'SEMI_AUTOMATIC_CANONICAL_FUNCTIONAL_PATH_AGREEMENT'}
