"""A2 interaction delegate; a versioned caller supplies the validated model and base gate."""
from a23.interaction_p35 import INPUT_FEATURES, probability, design
from confidence_p21 import model_logit


class Gate:
    def with_evidence(self,values):
        parent=self

        class Decision:
            def decide(self,raw,decision,search_complete,can_encode):
                old=parent.base.decide(raw,decision,search_complete,can_encode)
                if old['risk_score'] is None:
                    return old
                z=model_logit(raw,decision,parent.frequencies,parent.base.model)
                p=probability(z,values,parent.model); threshold=parent.model['threshold']
                accept=threshold is not None and p>=threshold
                return {'accepted':accept,'reason':'P35_INTERACTION_ACCEPT' if accept else 'P35_INTERACTION_REJECT',
                    'risk_score':p,'calibrated_probability':None,'threshold':threshold,
                    'base_risk_score':old['risk_score'],'roles_evidence':dict(zip(INPUT_FEATURES,values,strict=True)),
                    'a2_interaction_design':list(design(z,values)),
                    'score_target':'SEMI_AUTOMATIC_CANONICAL_FUNCTIONAL_PATH_AGREEMENT'}

        return Decision()
