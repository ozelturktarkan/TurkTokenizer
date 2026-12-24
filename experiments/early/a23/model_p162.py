"""Independent ID candidate scores with a model-bound A2; stable P21 unchanged."""
from collections import Counter
import json
from pathlib import Path
import torch
from a23.runtime import P21Scorer, Scores, BoundGate, Tokenizer
from stable_p21 import ROOT, digest, verify_lock
from experiments.p162_id_selector.model import ContextSelector, collate
from experiments.p162_id_selector.policy import lattice, target_known, encode_example


class Scorer:
    def __init__(self, checkpoint, device='cpu', base=None, provider=None):
        lock = verify_lock()
        payload = torch.load(checkpoint,map_location='cpu',weights_only=True)
        if payload['format'] != 'P162-A3-1' or payload['a1_contract_id'] != lock['a1_contract_id']:
            raise ValueError('P162_MODEL_CONTRACT')
        for name,expected in payload['inference_sources_sha256'].items():
            if digest(ROOT/name) != expected:
                raise ValueError('P162_SOURCE_CHANGED:'+name)
        self.base = base or P21Scorer(lock)
        if payload['base_model_id'] != self.base.model_id:
            raise ValueError('P162_BASE_MODEL_CHANGED')
        if provider is None:
            from typed_candidates_p21 import Analyzer
            provider = Analyzer()
        self.provider = provider
        self.a1_contract_id = lock['a1_contract_id']
        self.model_id = 'P162:'+digest(Path(checkpoint))
        self.config,self.vocab = payload['config'],payload['vocabulary']
        self.device = torch.device(device)
        self.model = ContextSelector(self.config,self.vocab).to(self.device)
        self.model.load_state_dict(payload['state_dict'],strict=True)
        self.model.eval()
        self.context_cache = {}
        self.fallback_counts = Counter()

    def encoded_row(self, words, index, keys):
        context,reason = lattice(words,index,keys,self.provider,self.config,self.context_cache)
        if not reason and not target_known(keys,self.vocab):
            reason = 'UNKNOWN_TARGET_ROOT_OR_EVENT_ID'
        if reason:
            self.fallback_counts[reason] += 1
            return None
        return {'encoded':encode_example({'words':words,'index':index,'keys':keys,'context_keys':context},self.vocab)}

    @torch.no_grad()
    def score_many(self, inputs):
        old = [self.base.score(w,i,k) for w,i,k in inputs]
        new = list(old)
        rows,positions = [],[]
        for j,(w,i,k) in enumerate(inputs):
            row = self.encoded_row(w,i,k)
            if row is not None:
                positions.append(j)
                rows.append(row)
        if rows:
            scores = self.model(collate(rows,self.device)).cpu().tolist()
            for n,j in enumerate(positions):
                raw = tuple(scores[n][:len(inputs[j][2])])
                # Selection totals are PURE neural scores. Historical local
                # evidence survives only as A2 input; context accounts for total.
                new[j] = Scores(raw,old[j].local,tuple(v-l for v,l in zip(raw,old[j].local)))
                new[j].validate(len(raw))
        return old,new,set(positions)

    def score(self, words, index, keys):
        return self.score_many([(words,index,keys)])[1][0]


def load_gate(scorer, directory):
    path = Path(directory)/'admission-model.json'
    model = json.loads(path.read_text(encoding='utf8'))
    if model['version'] != 'P162-PAIRED-A2-1':
        raise ValueError('P162_GATE_SCHEMA')
    if model['scorer_id'] != scorer.model_id or model['a1_contract_id'] != scorer.a1_contract_id:
        raise ValueError('P162_A2_A3_MISMATCH')
    for name,expected in model['dependencies_sha256'].items():
        if digest(ROOT/name) != expected:
            raise ValueError('P162_GATE_DEPENDENCY_CHANGED:'+name)
    from confidence_p21 import Gate
    delegate = Gate.__new__(Gate)
    delegate.model = model
    delegate.frequencies = json.loads((ROOT/'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    return BoundGate(delegate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,model_id='P162:'+digest(path))


def tokenizer(directory, device='cpu'):
    scorer = Scorer(Path(directory)/'model.pt',device)
    return Tokenizer(scorer,load_gate(scorer,directory))
