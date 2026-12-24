"""Score-only A3 and scorer-bound A2; candidate paths and emission stay P21."""
import copy
import math
from dataclasses import dataclass
from typing import Protocol
from bootstrap import ROOT
from stable_p21 import verify_lock,digest


@dataclass(frozen=True)
class Scores:
    total: tuple[float, ...]
    local: tuple[float, ...]
    context: tuple[float, ...]

    def validate(self, size):
        for values in (self.total,self.local,self.context):
            if len(values)!=size or not all(isinstance(v,(float,int)) and not isinstance(v,bool) and math.isfinite(v) for v in values):
                raise ValueError('A3_INVALID_SCORE_BATCH')


class Scorer(Protocol):
    model_id: str
    a1_contract_id: str

    def score(self, words: tuple[str, ...], index: int, keys: tuple[str, ...]) -> Scores: ...


class P21Scorer:
    def __init__(self, lock=None):
        lock=lock or verify_lock()
        from path_ranker_p21 import Ranker
        directory=ROOT/'results_architecture_p21/native-trained/model'
        self.ranker=Ranker(directory)
        self.model_id='P21:'+digest(directory/'weights.npy')+':'+digest(ROOT/'path_ranker_p21.py')
        self.a1_contract_id=lock['a1_contract_id']

    def score(self, words,index,keys):
        paths=[{'key':k} for k in keys]
        totals=self.ranker.score(words,index,paths)
        evidence=self.ranker._evidence_scores
        return Scores(tuple(totals),tuple(evidence[k][1] for k in keys),tuple(evidence[k][2] for k in keys))


class BoundGate:
    """A new scorer cannot silently inherit another scorer's fitted gate."""
    def __init__(self, delegate, *, scorer_id, a1_contract_id, model_id):
        if not all(isinstance(v,str) and v for v in (scorer_id,a1_contract_id,model_id)):
            raise ValueError('A2_MODEL_ID_REQUIRED')
        self.delegate=delegate;self.scorer_id=scorer_id;self.a1_contract_id=a1_contract_id;self.model_id=model_id

    def decide(self, raw,decision,search_complete,can_encode):
        # These eligibility checks remain outside any learned acceptance model.
        if decision is None: reason='NO_SUPPORTED_PATH'
        elif not search_complete: reason='INCOMPLETE_SEARCH'
        elif not can_encode: reason='MORPH_VOCAB_MISS'
        elif not decision.get('known_name_ambiguity'): reason='P21_MISSING_NAME_CHECK'
        elif decision['known_name_ambiguity'].get('veto'): reason='P21_KNOWN_NAME_ROOT_AMBIGUITY'
        elif not decision.get('context_evidence'): reason='P21_MISSING_CONTEXT_EVIDENCE'
        else: reason=None
        if reason:
            return {'accepted':False,'reason':reason,'risk_score':None,'calibrated_probability':None}
        # Gate code gets no mutable reference to the path used by the emitter.
        result=self.delegate.decide(raw,copy.deepcopy(decision),search_complete,can_encode)
        if not isinstance(result,dict) or type(result.get('accepted')) is not bool or not isinstance(result.get('reason'),str):
            raise ValueError('A2_INVALID_DECISION')
        for k in ['risk_score','calibrated_probability']:
            p=result.get(k)
            if p is not None and (isinstance(p,bool) or not isinstance(p,(float,int)) or not math.isfinite(p) or not 0<=p<=1):
                raise ValueError('A2_INVALID_CONFIDENCE')
        return result


def p21_gate(scorer):
    from confidence_p21 import Gate
    gate=Gate()
    # Only the known P21 score contract can bind the frozen P21 gate.
    expected='P21:'+digest(ROOT/'results_architecture_p21/native-trained/model/weights.npy')+':'+digest(ROOT/'path_ranker_p21.py')
    if scorer.model_id!=expected:raise ValueError('A2_P21_GATE_REQUIRES_P21_SCORER')
    return BoundGate(gate,scorer_id=expected,a1_contract_id=scorer.a1_contract_id,
        model_id='P21:'+digest(ROOT/'results_architecture_p21/admission-model.json'))


def checked_ranker(scorer):
    from path_ranker_p21 import Ranker

    class RankerAdapter(Ranker):
        def __init__(self): self.layout='split'

        def score(self,words,index,paths):
            # A3 receives immutable canonical key strings, never the mutable
            # candidate dictionary or its physical root/affix realizations.
            keys=tuple(p['key'] for p in paths)
            result=scorer.score(tuple(words),index,keys)
            if not isinstance(result,Scores):raise ValueError('A3_SCORE_BATCH_REQUIRED')
            result.validate(len(keys))
            self._evidence_scores={k:(result.total[i],result.local[i],result.context[i]) for i,k in enumerate(keys)}
            return list(result.total)

    return RankerAdapter()


class Tokenizer:
    def __init__(self,scorer=None,gate=None):
        lock=verify_lock();self.a1_contract_id=lock['a1_contract_id']
        self.scorer=scorer if scorer is not None else P21Scorer(lock)
        self.gate=gate if gate is not None else p21_gate(self.scorer)
        if self.scorer.a1_contract_id!=self.a1_contract_id or self.gate.a1_contract_id!=self.a1_contract_id:
            raise ValueError('A23_A1_CONTRACT_MISMATCH')
        if self.gate.scorer_id!=self.scorer.model_id:raise ValueError('A2_A3_MODEL_PAIR_MISMATCH')
        from codec_p21 import Tokenizer as Codec
        from typed_candidates_p21 import Analyzer
        self.codec=Codec();self.analyzer=Analyzer();self.ranker=checked_ranker(self.scorer)
        if self.analyzer.manifest()!=lock['native_manifest']:raise ValueError('A23_NATIVE_ENGINE_CHANGED')

    def decode(self,ids):return self.codec.decode(ids)

    def encode(self,text):return self.analyze_sentence(text)['input_ids']

    def analyze_sentence(self,text):
        from context_p21 import prepare_text
        from pipeline_p21 import propose,emit
        plan=prepare_text(text);proposals=propose(plan,self.ranker,self.analyzer,self.codec)
        ids,spans=emit(plan,proposals,self.gate,self.codec)
        return {'raw':text,'input_ids':ids,'spans':spans,'tokenizer_version':'A23-EXPERIMENT-1',
            'production_selected':False,'release_channel':'experiment','lossless':True,
            'layers':{'a1':self.a1_contract_id,'a3':self.scorer.model_id,'a2':self.gate.model_id}}
