"""Experimental A3 adapter. Deliberately has no inherited P21 A2 gate."""
from pathlib import Path
import torch
from a23.runtime import P21Scorer, Scores
from stable_p21 import digest, verify_lock
from bootstrap import ROOT
from experiments.p152_context_selector.model import ContextSelector, collate


class Scorer:
    def __init__(self, checkpoint, device='cpu'):
        lock = verify_lock()
        payload = torch.load(checkpoint, map_location='cpu', weights_only=True)
        if payload['format'] != 'P152-PROFILE-ONLY-1' or payload['a1_contract_id'] != lock['a1_contract_id']:
            raise ValueError('P152_MODEL_CONTRACT')
        for name, expected in payload['inference_sources_sha256'].items():
            if digest(ROOT/name) != expected:
                raise ValueError('P152_INFERENCE_SOURCE_CHANGED:'+name)
        self.base = P21Scorer(lock)
        if payload['base_model_id'] != self.base.model_id:
            raise ValueError('P152_BASE_MODEL_CHANGED')
        self.a1_contract_id = lock['a1_contract_id']
        self.model_id = 'P152:'+digest(Path(checkpoint))
        self.device = torch.device(device)
        self.model = ContextSelector(payload['model_config']).to(self.device)
        self.model.load_state_dict(payload['state_dict'], strict=True)
        self.model.eval()

    @torch.no_grad()
    def score(self, words, index, keys):
        old = self.base.score(words, index, keys)
        if not keys:
            return old
        row = {'words': words, 'index': index, 'keys': keys, 'base_total': old.total}
        delta = self.model.residual(collate([row], self.device))[0, :len(keys)].cpu().tolist()
        # Add to original P21 precision. A zero residual is exactly the old score.
        total = [before+d for before, d in zip(old.total, delta)]
        result = Scores(tuple(total), old.local, tuple(v+d for v, d in zip(old.context, delta)))
        result.validate(len(keys))
        return result
