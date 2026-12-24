"""CALIB-only operating point with an explicit finite-sample margin.

The Wilson lower score is an operational margin, not a population guarantee:
tokens within documents correlate and thresholds/models are selected.
"""
import hashlib
import json
from consensus_p10g import ROOT,RESULTS

VERSION='P10M-CALIB-MARGIN-1'


class Gate:
    def __init__(self):
        self.policy=json.loads((RESULTS/'margin-policy.json').read_text(encoding='utf8'))
        for name,sha in self.policy['dependency_sha256'].items():
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=sha:raise ValueError('P10M_DEPENDENCY_CHANGED:'+name)
        if self.policy['selected_model']=='P10':
            from confidence_p10 import Gate as Base
        else:
            from consensus_p10g import Gate as Base
        self.base=Base();self.model=self.base.model

    def score(self,raw,decision):return self.base.score(raw,decision)

    def decide(self,raw,decision,search_complete,can_encode):
        if decision is None:reason='NO_SUPPORTED_PATH'
        elif not search_complete:reason='INCOMPLETE_SEARCH'
        elif not can_encode:reason='MORPH_VOCAB_MISS'
        else:
            score=self.score(raw,decision);threshold=self.policy['threshold'];accepted=threshold is not None and score>=threshold
            return {'accepted':accepted,'reason':'P10M_MARGIN_ACCEPTED' if accepted else 'P10M_MARGIN_REJECTED',
                    'risk_score':score,'calibrated_probability':None}
        return {'accepted':False,'reason':reason,'risk_score':None,'calibrated_probability':None}
