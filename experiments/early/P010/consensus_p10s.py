"""Conservative consistency veto over the frozen learned P10G risk gate.

If P9 would publish a different functional path, two accepted interpretations
conflict. Publish BPE in that case. No label, word list or DEV threshold enters
this rule; P10G scores and threshold remain frozen.
"""
from consensus_p10g import Gate as LearnedGate

VERSION='P10S-TRUSTED-DISAGREEMENT-VETO-1'


class Gate(LearnedGate):
    def decide(self,raw,decision,search_complete,can_encode):
        if decision and search_complete and can_encode:
            s=decision['selector_stability']
            if s['reference_accepted'] and not s['reference_agrees']:
                return {'accepted':False,'reason':'TRUSTED_SELECTORS_DISAGREE',
                        'risk_score':None,'calibrated_probability':None}
        return super().decide(raw,decision,search_complete,can_encode)
