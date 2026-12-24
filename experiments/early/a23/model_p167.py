"""P166 A3 unchanged; separately bound composite A2 with runtime provenance."""
from types import SimpleNamespace
from a23.runtime import BoundGate, Tokenizer as RuntimeTokenizer, checked_ranker, p21_gate
from a23.model_p166 import Scorer, load_gate as load_p166_gate
from stable_p21 import ROOT, digest
from experiments.p167_scoped_a2.provenance import Proofs, Router, VERSION, fingerprint

PARENT = ROOT/'experiments/p166_pair_local/runs/20261127T205207689332Z'


def bundle(base=None):
    scorer = Scorer(base)
    baseline = p21_gate(scorer.base)
    changed = load_p166_gate(scorer,PARENT)
    proofs = Proofs(scorer.model_id,scorer.base.model_id,scorer.a1_contract_id)
    manifest = {'version':'P167-SCOPED-A2-1','provenance_version':VERSION,
        'scorer_id':scorer.model_id,'a1_contract_id':scorer.a1_contract_id,
        'base_scorer_id':scorer.base.model_id,'unchanged_gate_id':baseline.model_id,
        'changed_gate_id':changed.model_id,'changed_gate_source':str(PARENT.relative_to(ROOT)/'admission-model.json'),
        'routing':'FULL_SCORE_AND_EVIDENCE_IDENTITY_USES_P21_OTHERWISE_P166',
        'sources_sha256':{n:digest(ROOT/n) for n in ('a23/model_p167.py',
            'experiments/p167_scoped_a2/provenance.py','a23/runtime.py','a23/model_p166.py',
            'experiments/p166_pair_local/rules.py')},
        'fitting':'REUSE_A2_ALREADY_FITTED_FOR_IDENTICAL_P166_A3_NO_REFIT',
        'threshold_retuned':False,'production_promoted':False}
    gate = BoundGate(Router(proofs,baseline,changed),scorer_id=scorer.model_id,
                     a1_contract_id=scorer.a1_contract_id,model_id='P167:'+fingerprint(manifest))
    return SimpleNamespace(scorer=scorer,baseline=baseline,changed=changed,proofs=proofs,gate=gate,manifest=manifest)


def vectors(scores):
    return {k:getattr(scores,k) for k in ('total','local','context')}


def ranker(session):
    from path_ranker_p21 import Ranker

    class Fixed:
        def __init__(self, inputs, values): self.inputs,self.values=inputs,values
        def score(self, words,index,keys):
            assert (words,index,keys)==self.inputs
            return self.values

    class ProvenanceRanker(Ranker):
        def __init__(self): self.layout='split'; self.trace=None
        def score(self,words,index,paths):
            keys=tuple(p['key'] for p in paths)
            before=session.scorer.base.score(tuple(words),index,keys)
            after=session.scorer.transform(keys,before)
            before.validate(len(keys));after.validate(len(keys))
            self.trace=(keys,before,after)
            self._evidence_scores={k:(after.total[i],after.local[i],after.context[i]) for i,k in enumerate(keys)}
            return list(after.total)
        def choose(self,words,index,paths,codec=None):
            self.trace=None
            decision=super().choose(words,index,paths,codec)
            if decision is None: return None
            keys,before,after=self.trace
            old=checked_ranker(Fixed((tuple(words),index,keys),before)).choose(words,index,paths,codec)
            return session.proofs.vectors(words[index],keys,vectors(before),vectors(after),old,decision)

    return ProvenanceRanker()


class Tokenizer(RuntimeTokenizer):
    def __init__(self, session=None):
        self.session=session or bundle()
        super().__init__(self.session.scorer,self.session.gate)
        self.ranker=ranker(self.session)


def tokenizer(): return Tokenizer()
