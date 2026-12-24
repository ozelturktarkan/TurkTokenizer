"""P120 causal BPE LM with an auxiliary output head, never auxiliary inputs.

All experiment arms must share LMConfig, initialization seed and optimizer.
Only auxiliary targets/weight may differ. No model or tokenizer downloads.
"""
from dataclasses import asdict, dataclass
import math
from typing import Optional

import torch
from torch import nn
from torch.nn import functional as F


@dataclass(frozen=True)
class LMConfig:
    vocab_size: int
    aux_labels: int
    bos_id: int
    eos_id: int
    pad_id: int
    max_length: int = 256
    d_model: int = 192
    n_layers: int = 4
    n_heads: int = 4
    d_ff: int = 768
    dropout: float = 0.1

    def __post_init__(self):
        for name in ("vocab_size", "aux_labels", "max_length", "d_model",
                     "n_layers", "n_heads", "d_ff"):
            if type(getattr(self, name)) is not int or getattr(self, name) <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if self.d_model % self.n_heads:
            raise ValueError("d_model must be divisible by n_heads")
        special = (self.bos_id, self.eos_id, self.pad_id)
        if any(type(i) is not int or not 0 <= i < self.vocab_size for i in special):
            raise ValueError("special token IDs must be inside vocabulary")
        if len(set(special)) != 3:
            raise ValueError("BOS, EOS and PAD must have distinct IDs")
        if not 0.0 <= self.dropout < 1.0:
            raise ValueError("dropout must be in [0, 1)")

    def as_dict(self):
        return asdict(self)


class CausalSelfAttention(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.n_heads = config.n_heads
        self.head_dim = config.d_model // config.n_heads
        self.dropout = config.dropout
        self.qkv = nn.Linear(config.d_model, 3 * config.d_model, bias=True)
        self.proj = nn.Linear(config.d_model, config.d_model, bias=True)
        self.residual_dropout = nn.Dropout(config.dropout)

    def forward(self, x, allowed):
        b, t, d = x.shape
        q, k, v = self.qkv(x).view(
            b, t, 3, self.n_heads, self.head_dim
        ).permute(2, 0, 3, 1, 4).unbind(0)
        # Boolean True means a key may participate. The mask already contains
        # both causal ordering and key padding, so is_causal stays False.
        y = F.scaled_dot_product_attention(
            q, k, v, attn_mask=allowed, is_causal=False,
            dropout_p=self.dropout if self.training else 0.0,
        )
        y = y.transpose(1, 2).contiguous().view(b, t, d)
        return self.residual_dropout(self.proj(y))


class Block(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.norm1 = nn.LayerNorm(config.d_model)
        self.attention = CausalSelfAttention(config)
        self.norm2 = nn.LayerNorm(config.d_model)
        self.mlp = nn.Sequential(
            nn.Linear(config.d_model, config.d_ff),
            nn.GELU(),
            nn.Linear(config.d_ff, config.d_model),
            nn.Dropout(config.dropout),
        )

    def forward(self, x, allowed, valid):
        x = x + self.attention(self.norm1(x), allowed)
        x = x + self.mlp(self.norm2(x))
        return x * valid


class CausalLM(nn.Module):
    def __init__(self, config: LMConfig):
        super().__init__()
        self.config = config
        self.token_embedding = nn.Embedding(
            config.vocab_size, config.d_model, padding_idx=config.pad_id
        )
        self.position_embedding = nn.Embedding(config.max_length, config.d_model)
        self.input_dropout = nn.Dropout(config.dropout)
        self.blocks = nn.ModuleList([Block(config) for _ in range(config.n_layers)])
        self.final_norm = nn.LayerNorm(config.d_model)
        self.lm_head = nn.Linear(config.d_model, config.vocab_size, bias=False)
        self.aux_head = nn.Linear(config.d_model, config.aux_labels, bias=True)
        self.apply(self._initialize)
        # Exactly one shared Parameter, not a copy kept in sync by convention.
        self.lm_head.weight = self.token_embedding.weight
        # Residual branches accumulate across depth.
        residual_std = 0.02 / math.sqrt(2 * config.n_layers)
        for block in self.blocks:
            nn.init.normal_(block.attention.proj.weight, std=residual_std)
            nn.init.normal_(block.mlp[2].weight, std=residual_std)
        self.register_buffer(
            "_causal", torch.ones(config.max_length, config.max_length,
                                  dtype=torch.bool).tril(),
            persistent=False,
        )
        assert self.lm_head.weight is self.token_embedding.weight

    @staticmethod
    def _initialize(module):
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)
            if isinstance(module, nn.Embedding) and module.padding_idx is not None:
                with torch.no_grad():
                    module.weight[module.padding_idx].zero_()
        elif isinstance(module, nn.LayerNorm):
            nn.init.ones_(module.weight)
            nn.init.zeros_(module.bias)

    def forward(self, tokens, attention_mask=None, return_aux=True):
        """tokens: int64 [B,T]; mask: [B,T] observed/non-padding positions.

        Auxiliary labels are deliberately absent from this interface.
        Output logits at t predict the next BPE token (targets supplied outside).
        Padding query logits are zero and do not carry learned information.
        """
        if tokens.ndim != 2 or tokens.dtype != torch.long:
            raise ValueError("tokens must be int64 [batch, sequence]")
        b, t = tokens.shape
        if b == 0 or not 1 <= t <= self.config.max_length:
            raise ValueError("empty batch or invalid sequence length")
        if attention_mask is None:
            observed = tokens.ne(self.config.pad_id)
        else:
            if attention_mask.shape != tokens.shape:
                raise ValueError("attention_mask must match tokens")
            observed = attention_mask.to(device=tokens.device, dtype=torch.bool)
        # cumsum also keeps visible-token positions invariant to left padding.
        positions = (observed.long().cumsum(dim=1) - 1).clamp(min=0)
        valid = observed.unsqueeze(-1).to(self.token_embedding.weight.dtype)
        x = self.token_embedding(tokens) + self.position_embedding(positions)
        x = self.input_dropout(x) * valid
        allowed = self._causal[:t, :t][None, None, :, :] & observed[:, None, None, :]
        # Fully padded query rows are explicitly allowed to attend to themselves.
        # Their values and final outputs are zeroed. This avoids undefined
        # all-masked softmax rows even on older SDPA backends.
        diagonal = torch.eye(t, dtype=torch.bool, device=tokens.device)[None, None]
        allowed = allowed | (diagonal & ~observed[:, None, :, None])
        for block in self.blocks:
            x = block(x, allowed, valid)
        hidden = self.final_norm(x) * valid
        logits = self.lm_head(hidden) * valid
        aux_logits = self.aux_head(hidden) * valid if return_aux else None
        return {"logits": logits, "aux_logits": aux_logits}

    def parameter_counts(self):
        # parameters() deduplicates the tied embedding/output Parameter.
        total = sum(p.numel() for p in self.parameters())
        auxiliary = sum(p.numel() for p in self.aux_head.parameters())
        return {"total": total, "core": total - auxiliary,
                "auxiliary": auxiliary, "tied_embedding": True}


def build_model(config: LMConfig, seed: int):
    """Deterministic CPU initialization; deliberately sets the Torch RNG seed."""
    torch.manual_seed(seed)
    return CausalLM(config)


def lm_losses(logits, targets, aux_logits=None, aux_targets=None,
              aux_mask=None, aux_weight=0.0):
    """Return additive accounting plus mean losses for training.

    CE includes every targets != -100 position.
    Auxiliary BCE averages over all K labels at selected word-boundary rows.
    Missing auxiliary targets are only permitted when auxiliary weight is zero.
    """
    if logits.ndim != 3 or targets.shape != logits.shape[:2]:
        raise ValueError("logits/targets shapes must be [B,T,V]/[B,T]")
    if targets.dtype != torch.long:
        raise ValueError("targets must be int64")
    if not math.isfinite(float(aux_weight)) or aux_weight < 0:
        raise ValueError("aux_weight must be finite and nonnegative")
    ce_count = targets.ne(-100).sum()
    ce_sum = F.cross_entropy(
        logits.float().reshape(-1, logits.shape[-1]), targets.reshape(-1),
        ignore_index=-100, reduction="sum",
    )
    ce_mean = ce_sum / ce_count.clamp_min(1)
    if aux_targets is None:
        if aux_weight != 0:
            raise ValueError("nonzero auxiliary weight requires targets")
        if aux_mask is not None:
            raise ValueError("aux_mask without aux_targets")
        aux_sum = (aux_logits.float().sum() * 0 if aux_logits is not None
                   else logits.float().sum() * 0)
        aux_count = torch.zeros((), dtype=torch.long, device=logits.device)
        aux_rows = aux_count
    else:
        if aux_logits is None or aux_logits.shape != aux_targets.shape:
            raise ValueError("auxiliary logits/targets must share [B,T,K] shape")
        if aux_logits.ndim != 3 or aux_logits.shape[:2] != targets.shape:
            raise ValueError("invalid auxiliary dimensions")
        if aux_mask is None or aux_mask.shape != targets.shape:
            raise ValueError("aux_mask must be [B,T]")
        selected = aux_mask.to(device=aux_logits.device, dtype=torch.bool)
        # Select first so unselected padding sentinels cannot create NaNs.
        chosen_logits = aux_logits[selected].float()
        chosen_targets = aux_targets[selected].float()
        aux_rows = selected.sum()
        aux_count = aux_rows * aux_logits.shape[-1]
        aux_sum = F.binary_cross_entropy_with_logits(
            chosen_logits, chosen_targets, reduction="sum"
        )
    aux_mean = aux_sum / aux_count.clamp_min(1)
    return {
        "total": ce_mean + float(aux_weight) * aux_mean,
        "ce_sum": ce_sum, "ce_count": ce_count, "ce_mean": ce_mean,
        "aux_sum": aux_sum, "aux_count": aux_count, "aux_rows": aux_rows,
        "aux_mean": aux_mean,
    }
