"""Observed follow-up: expose the fixed C1 unaries to bounded plan proposals.

Same final objective as C1. Existing AB04 proposal machinery changes only
bounded inventory priorities; no new weights, grammar or model fit.
"""
from common import Runtime
from context_ranker import Ranker
from joint_proposals import JointProposalSelector

class ContextProposalSelector(JointProposalSelector):
    def __init__(self,model,rows,context_model):
        super().__init__(model,rows,8,1,'all');self.ranker=Ranker(context_model)
    def _unaries(self,tokens,block):
        scores=super()._unaries(tokens,block)
        for i in block:
            for aid,v in self.ranker.token(tokens,i).items():scores[i][aid]+=v
        return scores
    def manifest(self):
        return {**super().manifest(),'selection_followup':'S01-CP1','same_final_objective_as':'C1',
                'contextual_candidate_ranker':True,'context_weight':1.,'single_charge_candidate_costs':False,
                'additional_model_fit':False,'candidate_coverage_changed':False}

def make_proposal_runtime(analyzer,model,context_model):
    r=Runtime(analyzer=analyzer,context_mode='hybrid');r.context_selector=ContextProposalSelector(model,analyzer.rows,context_model);return r
