from common import *
import torch
from torch import nn
from torch.nn import functional as F
from adapter import CandidateAdapter
from p129_relation_model import build as old_build

ARMS = ('plain', 'graph', 'scrambled')

def batch(records, device):
    B = len(records); T = max(len(r['ids']) for r in records)
    W = max(len(r['candidate_features']) for r in records)
    N = max(1, max(len(c) for r in records for c in r['candidate_features']))
    L = max(1, max((len(f) for r in records for c in r['candidate_features'] for f in c), default=0))
    E = max(1, max(len(r['edges']) for r in records))
    ids = torch.full((B,T),151643,dtype=torch.long); mask = torch.zeros((B,T),dtype=torch.bool)
    wi = torch.full((B,T),-1,dtype=torch.long)
    features = torch.zeros((B,W,N,L),dtype=torch.long); scores = torch.zeros((B,W,N))
    cm = torch.zeros((B,W,N),dtype=torch.bool); edges = torch.zeros((B,E,3),dtype=torch.long)
    wrong_f = torch.zeros_like(features); wrong_s = torch.zeros_like(scores); wrong_m = torch.zeros_like(cm); wrong_e = torch.zeros_like(edges)
    for b, r in enumerate(records):
        nt = len(r['ids']); nw = len(r['candidate_features'])
        assert nt == len(r['word_ids']) and nw > 1
        assert all(-1 <= i < nw for i in r['word_ids'])
        ids[b,:nt] = torch.tensor(r['ids']); mask[b,:nt] = True; wi[b,:nt] = torch.tensor(r['word_ids'])
        for w, candidates in enumerate(r['candidate_features']):
            assert len(candidates) == len(r['candidate_scores'][w])
            for n, f in enumerate(candidates):
                assert all(0 <= i < 24 for i in f)
                features[b,w,n,:len(f)] = torch.tensor(f)
                scores[b,w,n] = r['candidate_scores'][w][n]; cm[b,w,n] = True
        if r['edges']:
            ed = torch.tensor(r['edges'])
            assert ((ed[:,:2] >= 0) & (ed[:,:2] < nw)).all() and ((ed[:,2] > 0) & (ed[:,2] < 7)).all()
            edges[b,:len(ed)] = ed
        # Move each complete candidate bundle AND graph endpoint by the same
        # nonzero, context-specific rotation; preserve their counts and scores.
        shift = 1 + r['shuffle_seed'] % (nw-1)
        wrong_f[b,:nw] = features[b,:nw].roll(shift, 0)
        wrong_s[b,:nw] = scores[b,:nw].roll(shift, 0)
        wrong_m[b,:nw] = cm[b,:nw].roll(shift, 0)
        if r['edges']:
            wrong = edges[b,:len(r['edges'])].clone()
            wrong[:,:2] = (wrong[:,:2]+shift) % nw
            wrong_e[b,:len(wrong)] = wrong
    assert torch.isfinite(scores).all()
    labels = torch.tensor([r['target'] for r in records],dtype=torch.long)
    return {k:v.to(device) for k,v in dict(ids=ids,mask=mask,word_ids=wi,features=features,scores=scores,
        candidate_mask=cm,edges=edges,wrong_features=wrong_f,wrong_scores=wrong_s,
        wrong_mask=wrong_m,wrong_edges=wrong_e,labels=labels).items()}

class P130LM(nn.Module):
    def __init__(self, language, label_ids, rank=32, seed=130):
        super().__init__()
        self.language = language
        self.language.requires_grad_(False)
        torch.manual_seed(seed+130000)
        self.adapter = CandidateAdapter(language.config.hidden_size, rank, 24, 7)
        assert self.adapter.rho == config()['rho'] and self.adapter.epsilon == config()['epsilon']
        self.register_buffer('label_ids', torch.tensor(label_ids,dtype=torch.long), persistent=False)

    def assert_contract(self):
        assert all(not p.requires_grad for p in self.language.parameters())
        assert all(p.requires_grad and p.dtype == torch.float32 for p in self.adapter.parameters())

    def forward(self, b, arm):
        assert arm in ARMS
        base = self.language.causal_model
        emb = base.get_input_embeddings()(b['ids'])
        if arm == 'plain':
            inputs = emb
        else:
            f,s,m,e = ('features','scores','candidate_mask','edges') if arm == 'graph' else ('wrong_features','wrong_scores','wrong_mask','wrong_edges')
            inputs = self.adapter(emb,b['word_ids'],b[f],b[s],b[m],b[e])
        pos = (b['mask'].long().cumsum(-1)-1).clamp_min(0)
        # Keep autograd through the frozen LM: no no_grad() during training.
        hidden = base.model(inputs_embeds=inputs,attention_mask=b['mask'],position_ids=pos,
                            use_cache=False,return_dict=True).last_hidden_state
        last = hidden[torch.arange(len(hidden),device=hidden.device),b['mask'].sum(-1)-1]
        return F.linear(last,base.get_output_embeddings().weight.index_select(0,self.label_ids)).float()

    def snapshot(self):
        return {n:p.detach().cpu().clone() for n,p in self.adapter.named_parameters()}

    def restore(self, state):
        pp = dict(self.adapter.named_parameters())
        assert set(pp) == set(state)
        with torch.no_grad():
            for n,p in pp.items():
                assert p.shape == state[n].shape and state[n].dtype == torch.float32 and state[n].isfinite().all(), n
                p.copy_(state[n].to(p.device))
        self.assert_contract()

    def counts(self):
        return dict(trainable=sum(p.numel() for p in self.adapter.parameters()),
                    frozen=sum(p.numel() for p in self.language.parameters()))

    def frozen_hash(self):
        return tensor_hash(self.language.named_parameters())

def build(seed, device='cuda', return_old=False):
    manifest = read(BASE/'data/manifest.json')
    old = old_build(seed,len(read(BASE/'data/schema.json')['features']),manifest['label_token_ids'],device=device)
    path = P129/'models'/f'plain-{seed}.pt'
    receipt = read(P129/'results'/f'train-plain-{seed}.json')
    assert receipt['status'] == 'COMPLETE' and sha(path) == receipt['checkpoint_sha256']
    checkpoint = torch.load(path,map_location='cpu',weights_only=False)
    assert checkpoint['arm'] == 'plain' and checkpoint['seed'] == seed and checkpoint['step'] == receipt['steps']
    old.restore(checkpoint['state'])
    model = P130LM(old.language, manifest['label_token_ids'], config()['adapter_rank'], seed).to(device)
    model.assert_contract()
    if return_old:
        return model, old
    return model
