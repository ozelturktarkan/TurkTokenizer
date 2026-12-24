"""Explicit AB00, AB04-P8, and joint arms with one charge per learned score."""
import bootstrap
from bootstrap import ROOT
from common import GlobalSelector
from r5.relations import RelationPlanner
from r5.ngram import NgramModel
from joint_proposals import JointProposalSelector
from context_s02 import ContiguousPhrasePlanner
from context_s05 import FrozenVoiceViews
from ranker_s06 import S06Ranker


class ContiguousNativePlanner(RelationPlanner):
    def noun_phrases(self,tokens,indices):
        runs=[]
        for i in indices:
            if not runs or i!=runs[-1][-1]+1:runs.append([])
            runs[-1].append(i)
        return [p for run in runs for p in super(ContiguousNativePlanner,self).noun_phrases(tokens,run)]


class ContextScoreMixin:
    def _unaries(self,tokens,block):
        scores=super()._unaries(tokens,block)
        for i in block:
            for aid,value in self.ranker.token(tokens,i).items():scores[i][aid]+=value
        return scores
    def manifest(self):
        return {**super().manifest(),'s06_context_model':self.ranker.model['version'],
                's06_context_score_charges':1,'s06_context_scale':1.,'s06_updated_on_TRAIN':True}


class AB00S06Selector(ContextScoreMixin,GlobalSelector):
    def __init__(self,model):
        super().__init__()
        self.ranker=S06Ranker(model)
        self.planner=ContiguousNativePlanner(frames=self.planner.frames,beam=self.planner.beam)
        self.ngram=NgramModel(ROOT/'models/ngram-canonical-s03.json')


class HybridS06Selector(ContextScoreMixin,JointProposalSelector):
    def __init__(self,views,rows,context):
        super().__init__(views,rows,8,1,'all')
        self.ranker=S06Ranker(context)


def make_selector(arm,views,rows,context=None):
    if arm=='ab00':return AB00S06Selector(context)
    if arm=='hybrid':selector=HybridS06Selector(views,rows,context)
    elif arm=='ab04':selector=JointProposalSelector(views,rows,8,1,'all')
    else:raise ValueError('Unknown S06 experiment arm: '+str(arm))
    selector.planner=ContiguousPhrasePlanner(frames=selector.planner.frames,beam=selector.planner.beam)
    ngram=NgramModel(ROOT/'models/ngram-canonical-s03.json')
    for s in [selector,selector.reference_selector]:
        s.ngram=ngram
        s.view_evidence.views=FrozenVoiceViews(rows)
    return selector
