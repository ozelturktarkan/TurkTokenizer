"""P10 gate with label-free P9/P10 decision stability features."""
import hashlib
import json
import math
from pathlib import Path

import bootstrap
from confidence_p10 import risk_features as base_features
from training_controls.architecture_p10.compare import common_key

ROOT=bootstrap.ROOT
RESULTS=ROOT/'results_architecture_p10g'
VERSION='P10G-SELECTOR-STABILITY-RISK-1'


def stability(new,old,admission):
    return {'reference_available':float(bool(old)),
        'reference_agrees':float(bool(old and new and common_key(old['path']['key'])==common_key(new['path']['key']))),
        'reference_accepted':float(admission['accepted']),
        'reference_risk_score':admission['risk_score'] or 0.,
        'reference_probability':old['model_probability'] if old else 0.}


def risk_features(raw,decision,frequencies):
    f=base_features(raw,decision,frequencies)
    ref=decision['selector_stability'];f.update(ref)
    f['reference_confident_disagreement']=ref['reference_accepted']*(1-ref['reference_agrees'])
    return f


class Gate:
    def __init__(self):
        self.path=RESULTS/'admission-model.json'
        self.model=json.loads(self.path.read_text(encoding='utf8'))
        if self.model['version']!=VERSION:raise ValueError('P10G_SCHEMA')
        for name,sha in self.model['dependency_sha256'].items():
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=sha:raise ValueError('P10G_DEPENDENCY_CHANGED:'+name)
        self.frequencies=json.loads((ROOT/'results_architecture_p10/frequency-baseline.json').read_text(encoding='utf8'))

    def score(self,raw,decision):
        f=risk_features(raw,decision,self.frequencies)
        z=sum(w*(f.get(k,0.)-mean)/scale for k,w,mean,scale in zip(
            self.model['keys'],self.model['weights'],self.model['means'],self.model['scales']))
        return 1/(1+math.exp(-max(-60.,min(60.,z))))

    def decide(self,raw,decision,search_complete,can_encode):
        if decision is None:reason='NO_SUPPORTED_PATH'
        elif not search_complete:reason='INCOMPLETE_SEARCH'
        elif not can_encode:reason='MORPH_VOCAB_MISS'
        else:
            score=self.score(raw,decision);threshold=self.model['threshold'];accepted=threshold is not None and score>=threshold
            return {'accepted':accepted,'reason':'P10G_STABLE_PATH_ACCEPTED' if accepted else 'P10G_RISK_REJECTED',
                    'risk_score':score,'calibrated_probability':None}
        return {'accepted':False,'reason':reason,'risk_score':None,'calibrated_probability':None}
