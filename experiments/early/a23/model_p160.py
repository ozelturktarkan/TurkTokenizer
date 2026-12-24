"""P160 typed complete-chain neural residual, model-bound A2; stable P21 untouched."""
import json
from pathlib import Path
import torch
from a23.runtime import P21Scorer, Scores, BoundGate, Tokenizer
from stable_p21 import ROOT, digest, verify_lock
from experiments.p160_tiny_selector.model import ContextSelector, collate
from experiments.p160_tiny_selector.policy import in_scope


class Scorer:
    def __init__(self, checkpoint, device='cpu', base=None):
        lock = verify_lock()
        payload = torch.load(checkpoint, map_location='cpu', weights_only=True)
        if payload['format'] != 'P160-A3-1' or payload['a1_contract_id'] != lock['a1_contract_id']:
            raise ValueError('P160_MODEL_CONTRACT')
        for name, expected in payload['inference_sources_sha256'].items():
            if digest(ROOT/name) != expected:
                raise ValueError('P160_SOURCE_CHANGED:'+name)
        self.base = base or P21Scorer(lock)
        if payload['base_model_id'] != self.base.model_id:
            raise ValueError('P160_BASE_MODEL_CHANGED')
        self.a1_contract_id = lock['a1_contract_id']
        self.model_id = 'P160:'+digest(Path(checkpoint))
        self.config = payload['config']
        self.vocab = payload['vocabulary']
        self.device = torch.device(device)
        self.model = ContextSelector(self.config,self.vocab).to(self.device)
        self.model.load_state_dict(payload['state_dict'], strict=True)
        self.model.eval()

    @torch.no_grad()
    def score_many(self, inputs):
        old = [self.base.score(w, i, k) for w, i, k in inputs]
        new = list(old)
        positions = [j for j, (w, i, k) in enumerate(inputs) if in_scope(w, k, self.config,self.vocab)]
        if positions:
            rows = [{'words': inputs[j][0], 'index': inputs[j][1], 'keys': inputs[j][2],
                     'base_total': old[j].total} for j in positions]
            delta = self.model.residual(collate(rows, self.device,self.vocab)).cpu().tolist()
            for n, j in enumerate(positions):
                d = delta[n][:len(inputs[j][2])]
                new[j] = Scores(tuple(v+x for v, x in zip(old[j].total, d)), old[j].local,
                                tuple(v+x for v, x in zip(old[j].context, d)))
                new[j].validate(len(d))
        return old, new, set(positions)

    def score(self, words, index, keys):
        return self.score_many([(words, index, keys)])[1][0]


def load_gate(scorer, directory):
    path = Path(directory)/'admission-model.json'
    model = json.loads(path.read_text(encoding='utf8'))
    if model['version'] != 'P160-PAIRED-A2-1':
        raise ValueError('P160_GATE_SCHEMA')
    if model['scorer_id'] != scorer.model_id or model['a1_contract_id'] != scorer.a1_contract_id:
        raise ValueError('P160_A2_A3_MISMATCH')
    for name, expected in model['dependencies_sha256'].items():
        if digest(ROOT/name) != expected:
            raise ValueError('P160_GATE_DEPENDENCY_CHANGED:'+name)
    from confidence_p21 import Gate
    delegate = Gate.__new__(Gate)
    delegate.model = model
    delegate.frequencies = json.loads((ROOT/'results_architecture_p21/full-frequencies.json').read_text(encoding='utf8'))
    return BoundGate(delegate, scorer_id=scorer.model_id, a1_contract_id=scorer.a1_contract_id,
                     model_id='P160:'+digest(path))


def tokenizer(directory, device='cpu'):
    scorer = Scorer(Path(directory)/'model.pt', device)
    return Tokenizer(scorer, load_gate(scorer, directory))
