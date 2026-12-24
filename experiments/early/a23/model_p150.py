"""Headline casing experiment: frozen candidates/raw text, newly fitted A2."""
import json
from pathlib import Path
from a23.runtime import P21Scorer, Scores, BoundGate, Tokenizer
from stable_p21 import ROOT, digest
from experiments.p150_heading.rules import headline_end, paired_indices, mixed_vectors, tr_lower

BASE=ROOT/'experiments/p150_heading'


class Scorer:
    def __init__(self,base=None):
        self.base=base or P21Scorer()
        self.a1_contract_id=self.base.a1_contract_id
        self.model_id='P150:'+digest(ROOT/'a23/model_p150.py')+':'+digest(BASE/'rules.py')+':'+self.base.model_id

    def score(self,words,index,keys):
        original=self.base.score(words,index,keys)
        pair=paired_indices(words,index,keys)
        if not pair:return original
        end=headline_end(words)
        # This is a feature-only counterfactual. Native analysis/emission keeps raw text.
        neutral_words=tuple(tr_lower(w) if i<end else w for i,w in enumerate(words))
        neutral=self.base.score(neutral_words,index,keys)
        vectors=mixed_vectors(keys,(original.total,original.local,original.context),
                             (neutral.total,neutral.local,neutral.context),pair)
        return Scores(*vectors)


def load_gate(scorer,path=None):
    if path is None:path=Path((BASE/'LATEST_COMPLETE.txt').read_text(encoding='utf8').strip())
    path=Path(path)/'admission-model.json';model=json.loads(path.read_text(encoding='utf8'))
    if model['version']!='P150-REFITTED-A2-1':raise ValueError('P150_GATE_SCHEMA')
    if model['scorer_id']!=scorer.model_id or model['a1_contract_id']!=scorer.a1_contract_id:
        raise ValueError('P150_SCORER_GATE_MISMATCH')
    for name,expected in model['dependencies_sha256'].items():
        if digest(ROOT/name)!=expected:raise ValueError('P150_DEPENDENCY_CHANGED:'+name)
    from confidence_p21 import Gate
    delegate=Gate.__new__(Gate);delegate.model=model
    delegate.frequencies=json.loads((ROOT/'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    return BoundGate(delegate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                     model_id='P150:'+digest(path))


def tokenizer(path=None):
    scorer=Scorer()
    return Tokenizer(scorer,load_gate(scorer,path))
