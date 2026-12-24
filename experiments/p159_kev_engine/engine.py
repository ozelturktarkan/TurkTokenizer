"""Opt-in local pretrained decision engine. No generation or optimizer."""
import json
import time
from pathlib import Path
from experiments.p159_kev_engine.contract import make_record, decision


class LocalDecisionEngine:
    def __init__(self, checkpoint_directory, config):
        import torch
        from kev.checkpoint import Checkpoint, LoadOptions
        if not torch.cuda.is_available():
            raise RuntimeError('P159_CUDA_REQUIRED_NO_CPU_FALLBACK')
        self.config=config
        self.checkpoint=Checkpoint(str(checkpoint_directory))
        meta=self.checkpoint.meta
        if meta.base!=config['expected_base'] or not str(meta.base_revision).startswith(config['expected_base_revision_prefix']):
            raise ValueError('P159_UNEXPECTED_BACKBONE_REVISION')
        torch.cuda.reset_peak_memory_stats()
        self.tok,self.model=self.checkpoint.load('cuda',LoadOptions(dtype=torch.bfloat16,merge=True,
            backend='torch',attn='eager',cuda_graphs=False,fused=False))
        self.model.eval()
        self.model_id=config['model']

    def decide(self, words, index, keys):
        import torch
        from kev.model import ContextOverflow
        keys=tuple(keys)
        record=make_record(tuple(words),index,keys,self.config)
        try:
            enc=self.model.encode(self.tok,record,max_state=self.config['max_state_tokens'],
                max_branch=self.config['max_branch_tokens'],strict=True)
        except ContextOverflow as exc:
            return {'state':'OUT_OF_SCOPE','reason':str(exc),'selected_key':None,
                    'accepted_path':None,'a2_status':'UNFITTED_SHADOW_ONLY'}
        if enc.get('state_truncated'):
            raise ValueError('P159_SILENT_TRUNCATION')
        torch.cuda.synchronize(); started=time.perf_counter()
        with torch.inference_mode():
            logits=self.model.forward(enc)
            probabilities=torch.softmax(logits[0].float(),dim=-1).cpu().tolist()
        torch.cuda.synchronize()
        return decision(keys,probabilities,model_id=self.model_id,
            elapsed_seconds=time.perf_counter()-started,input_tokens=len(enc['ids']))
