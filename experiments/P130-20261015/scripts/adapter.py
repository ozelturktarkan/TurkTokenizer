"""Vectorized evaluation of Gemini v5's equations, checked against its exact source.

No per-token GPU .item() calls. Fixed dataset bounds are validated in collate.
Parameter names/initialization match the audited reference class.
"""
import torch
from torch import nn
from torch.nn import functional as F
from reference_adapter import P130SanitizedFeatureAdapter

class CandidateAdapter(P130SanitizedFeatureAdapter):
    def forward(self, e_t, word_ids, features_matrix, candidate_scores, candidate_mask, edges):
        scores = candidate_scores.float()
        if not torch.isfinite(scores).all():
            raise ValueError('candidate_scores must all be finite, including padding')
        with torch.amp.autocast(device_type=e_t.device.type, enabled=False):
            emb = e_t.float(); B, T, D = emb.shape; W = features_matrix.shape[1]
            assign = F.one_hot(word_ids+1, num_classes=W+1)[..., 1:].transpose(1, 2).float()
            count = assign.sum(-1); present = count > 0; safe = count.clamp_min(1)
            word = (assign @ emb) / safe.unsqueeze(-1)
            rms = torch.sqrt((assign @ emb.square().sum(-1).unsqueeze(-1)).squeeze(-1) / safe)
            z = self.D(F.layer_norm(word, (D,)))
            live_feature = features_matrix > 0
            n_features = live_feature.sum(-1)
            raw = (self.H(features_matrix) * live_feature.unsqueeze(-1)).sum(-2) / n_features.clamp_min(1).unsqueeze(-1)
            candidates = F.gelu(self.Candidate_NonLinear(raw))
            active = candidate_mask & (n_features > 0)
            candidates = candidates * active.unsqueeze(-1)
            masked = torch.where(candidate_mask, scores, torch.full_like(scores, -torch.finfo(torch.float32).max))
            probabilities = F.softmax(masked, -1)
            f = (candidates * probabilities.unsqueeze(-1)).sum(-2) * present.unsqueeze(-1)
            src, dst, rel = edges.unbind(-1)
            valid = (src >= 0) & (src < W) & (dst >= 0) & (dst < W) & (rel > 0) & (rel < self.num_relations)
            s = src.clamp(0, W-1); d = dst.clamp(0, W-1); r = rel.clamp(0, self.num_relations-1)
            valid = valid & present.gather(1, s) & present.gather(1, d)
            messages = torch.tanh(z.gather(1, s.unsqueeze(-1).expand(-1, -1, self.r)) + self.R(r))
            messages = messages * valid.unsqueeze(-1)
            g = torch.zeros_like(z).scatter_add(1, d.unsqueeze(-1).expand_as(messages), messages)
            degree = torch.zeros_like(count).scatter_add(1, d, valid.float())
            g = g / degree.clamp_min(1).sqrt().unsqueeze(-1)
            v = self.Up_m(f)*torch.sigmoid(self.Gate_m(f)) + self.Up_g(g)*torch.sigmoid(self.Gate_g(g))
            scale = torch.minimum(torch.ones_like(count), self.rho*rms/(v.norm(dim=-1)+self.epsilon))
            delta = v * scale.unsqueeze(-1) / safe.sqrt().unsqueeze(-1)
            correction = assign.transpose(1, 2) @ delta
            return (emb + correction).to(e_t.dtype)
