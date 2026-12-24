"""Context evidence and single-charge structural costs in shared decoding."""
from common import Runtime
from repair import RepairSelector
from context_ranker import Ranker

def repeated_cost(plan,tokens):
    # Native unaries already charge every chosen analysis once. Native plan
    # scores additionally charge its predicate and each role's phrase head.
    ids=[(plan['predicate'],plan['predicate_analysis_id'])]
    ids.extend((r['argument'],r['argument_analysis_id']) for r in plan['roles'])
    assert len({i for i,_ in ids})==len(ids)
    return sum(next(a['cost'] for a in tokens[i]['analysis']['analyses'] if a['analysis_id']==aid) for i,aid in ids)

class SelectionRepair(RepairSelector):
    def __init__(self,model,rows,context_model=None,single_cost=False):
        super().__init__(model,rows,8,1,True)
        self.ranker=Ranker(context_model) if context_model else None;self.single_cost=single_cost
    def _unaries(self,tokens,block):
        scores=super()._unaries(tokens,block)
        if self.ranker:
            for i in block:
                for aid,value in self.ranker.token(tokens,i).items():scores[i][aid]+=value
        return scores
    def _plan_inventory(self,tokens,scope):
        plans,audit=super()._plan_inventory(tokens,scope)
        if self.single_cost:
            plans=[{**p,'score':p['score']+repeated_cost(p,tokens)} for p in plans]
        return plans,audit
    def manifest(self):
        return {**super().manifest(),'selection_repair':'AB00-R1-S01-v0.1.0',
                'contextual_candidate_ranker':self.ranker is not None,'context_weight':1. if self.ranker else 0.,
                'single_charge_candidate_costs':self.single_cost,'local_plan_inventory_changed':False,
                'candidate_coverage_changed':False,'margin_changed':False}

def make_selection_runtime(analyzer,model,context_model=None,single_cost=False):
    runtime=Runtime(analyzer=analyzer,context_mode='hybrid')
    runtime.context_selector=SelectionRepair(model,analyzer.rows,context_model,single_cost)
    return runtime
