"""P166 local override with nominal-list veto, new fitted A2 and P21 scope guard."""
import json
import math
from pathlib import Path
from types import SimpleNamespace
from a23.runtime import P21Scorer,Scores,BoundGate,Tokenizer as RuntimeTokenizer,checked_ranker,p21_gate
from stable_p21 import ROOT,digest
from experiments.p166_pair_local.rules import apply
from experiments.p167_scoped_a2.provenance import Proofs as ParentProofs,fingerprint
from experiments.p168_noun_guard.rules import noun_list_evidence,VERSION

BASE=ROOT/'experiments/p168_noun_guard'


class Scorer:
    def __init__(self,base=None,provider=None):
        self.base=base or P21Scorer()
        if provider is None:
            from typed_candidates_p21 import Analyzer
            provider=Analyzer()
        self.provider=provider
        self.a1_contract_id=self.base.a1_contract_id
        self.model_id='P168:'+digest(ROOT/'a23/model_p168.py')+':'+digest(BASE/'rules.py')+':'+self.base.model_id

    def transform(self,words,index,keys,before):
        vectors,active=apply(keys,before.total,before.local,before.context)
        evidence=noun_list_evidence(words,index,self.provider) if active else None
        after=before if not active or evidence else Scores(*vectors)
        return after,evidence

    def score(self,words,index,keys):
        return self.transform(words,index,keys,self.base.score(words,index,keys))[0]


def vectors(scores):return {k:getattr(scores,k) for k in ('total','local','context')}


class Proofs(ParentProofs):
    def __init__(self,scorer):
        super().__init__(scorer.model_id,scorer.base.model_id,scorer.a1_contract_id)
        self.identity=('P168-FULL-SCORE-PROVENANCE-1',*self.identity[1:])
        self.scorer=scorer

    def vectors(self,words,index,keys,before,after,old,new):
        keys=tuple(keys)
        if not keys or len(set(keys))!=len(keys):raise ValueError('P168_INVALID_KEYS')
        values=[]
        for data in (before,after):
            v=tuple(tuple(data[k]) for k in ('total','local','context'))
            if any(len(x)!=len(keys) or any(not math.isfinite(n) for n in x) for x in v):raise ValueError('P168_INVALID_SCORES')
            values.append(v)
        expected,evidence=self.scorer.transform(words,index,keys,Scores(*values[0]))
        if tuple(getattr(expected,k) for k in ('total','local','context'))!=values[1]:raise ValueError('P168_RULE_MISMATCH')
        for d,v in zip((old,new),values):
            winner=min(range(len(keys)),key=lambda i:(-v[0][i],keys[i]))
            if d is None or d['candidate_paths']!=len(keys) or d['path']['key']!=keys[winner] or d['score']!=v[0][winner]:
                raise ValueError('P168_DECISION_MISMATCH')
        return self._seal(words[index],old,new,values[0]!=values[1],('full_vectors',keys,values,evidence))


class Router:
    def __init__(self,proofs,baseline,changed):self.proofs,self.baseline,self.changed=proofs,baseline,changed
    def decide(self,raw,decision,search_complete,can_encode):
        changed,plain=self.proofs.resolve(raw,decision)
        gate=self.changed if changed else self.baseline
        return dict(gate.decide(raw,plain,search_complete,can_encode),p168_branch='P168_CHANGED' if changed else 'P21_UNCHANGED')


def load_gate(scorer,directory,proofs=None):
    path=Path(directory)/'admission-model.json';model=json.loads(path.read_text(encoding='utf8'))
    if model['version']!='P168-REFITTED-A2-1' or model['scorer_id']!=scorer.model_id or model['a1_contract_id']!=scorer.a1_contract_id:
        raise ValueError('P168_A2_A3_MISMATCH')
    for n,h in model['dependencies_sha256'].items():
        if digest(ROOT/n)!=h:raise ValueError('P168_DEPENDENCY_CHANGED:'+n)
    from confidence_p21 import Gate
    delegate=Gate.__new__(Gate);delegate.model=model
    delegate.frequencies=json.loads((ROOT/'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    changed=BoundGate(delegate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,model_id='P168-fit:'+digest(path))
    baseline=p21_gate(scorer.base);proofs=proofs or Proofs(scorer)
    manifest={'version':'P168-SCOPED-A2-1','guard_version':VERSION,'scorer_id':scorer.model_id,
        'a1_contract_id':scorer.a1_contract_id,'unchanged_gate_id':baseline.model_id,'changed_gate_id':changed.model_id,
        'routing':'P21_FOR_FULL_SCORE_IDENTITY_P168_NEW_A2_FOR_CHANGED_SCORES',
        'provenance_parent_sha256':digest(ROOT/'experiments/p167_scoped_a2/provenance.py')}
    gate=BoundGate(Router(proofs,baseline,changed),scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                   model_id='P168:'+fingerprint(manifest))
    return SimpleNamespace(scorer=scorer,proofs=proofs,baseline=baseline,changed=changed,gate=gate,manifest=manifest)


def ranker(scorer,proofs):
    from path_ranker_p21 import Ranker
    class Fixed:
        def __init__(self,inputs,score):self.inputs,self.values=inputs,score
        def score(self,words,index,keys):
            assert (words,index,keys)==self.inputs
            return self.values
    class Adapter(Ranker):
        def __init__(self):self.layout='split';self.trace=None;self.last_guard=None;self.last_old=None
        def score(self,words,index,paths):
            keys=tuple(p['key'] for p in paths)
            before=scorer.base.score(tuple(words),index,keys)
            after,evidence=scorer.transform(tuple(words),index,keys,before)
            before.validate(len(keys));after.validate(len(keys))
            self.trace=(keys,before,after);self.last_guard=evidence
            self._evidence_scores={k:(after.total[i],after.local[i],after.context[i]) for i,k in enumerate(keys)}
            return list(after.total)
        def choose(self,words,index,paths,codec=None):
            self.trace=None;self.last_guard=None;self.last_old=None
            decision=super().choose(words,index,paths,codec)
            if decision is None:return None
            keys,before,after=self.trace
            old=checked_ranker(Fixed((tuple(words),index,keys),before)).choose(words,index,paths,codec)
            self.last_old=old
            return proofs.vectors(tuple(words),index,keys,vectors(before),vectors(after),old,decision)
    return Adapter()


class Tokenizer(RuntimeTokenizer):
    def __init__(self,session):
        super().__init__(session.scorer,session.gate)
        self.ranker=ranker(session.scorer,session.proofs)


def tokenizer(directory):
    scorer=Scorer()
    return Tokenizer(load_gate(scorer,directory))
