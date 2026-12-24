"""Small raw-context / complete-canonical-path residual scorer, FP32."""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence, pad_sequence
from experiments.p152_context_selector.encoding import byte_ids, path_ids


def sequences(values, device):
    lengths = torch.tensor([len(v) for v in values], dtype=torch.long)
    padded = pad_sequence([torch.tensor(v, dtype=torch.long) for v in values], batch_first=True)
    return padded.to(device), lengths


def collate(rows, device):
    words = [byte_ids(w) for r in rows for w in r['words']]
    paths = [path_ids(k) for r in rows for k in r['keys']]
    wp, wl = sequences(words, device)
    pp, pl = sequences(paths, device)
    counts = [len(r['keys']) for r in rows]
    base = torch.full((len(rows), max(counts)), float('-inf'), device=device)
    for i, row in enumerate(rows):
        base[i, :counts[i]] = torch.tensor(row['base_total'], device=device)
    return {
        'word_bytes': wp, 'word_lengths': wl, 'path_bytes': pp, 'path_lengths': pl,
        'sentence_lengths': [len(r['words']) for r in rows], 'counts': counts,
        'indices': torch.tensor([r['index'] for r in rows], device=device),
        'base': base,
        'gold': torch.tensor([r['keys'].index(r['gold_key']) if r.get('gold_key') else 0 for r in rows], device=device),
    }


class ByteEncoder(nn.Module):
    def __init__(self, embedding, hidden):
        super().__init__()
        self.embedding = nn.Embedding(257, embedding, padding_idx=0)
        self.rnn = nn.LSTM(embedding, hidden, batch_first=True, bidirectional=True)

    def forward(self, padded, lengths):
        packed = pack_padded_sequence(self.embedding(padded), lengths, batch_first=True, enforce_sorted=False)
        _, (h, _) = self.rnn(packed)
        return torch.cat((h[-2], h[-1]), dim=1)


class ContextSelector(nn.Module):
    def __init__(self, config):
        super().__init__()
        c = config
        self.word_encoder = ByteEncoder(c['embedding'], c['word_hidden'])
        self.context_encoder = nn.LSTM(2*c['word_hidden'], c['context_hidden'], batch_first=True, bidirectional=True)
        self.path_encoder = ByteEncoder(c['embedding'], c['path_hidden'])
        self.path_projection = nn.Linear(2*c['path_hidden'], 2*c['context_hidden'])
        self.joint = nn.Linear(6*c['context_hidden'], c['joint_hidden'])
        self.output = nn.Linear(c['joint_hidden'], 1)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)

    def residual(self, batch):
        word_states = self.word_encoder(batch['word_bytes'], batch['word_lengths'])
        sentences = pad_sequence(list(word_states.split(batch['sentence_lengths'])), batch_first=True)
        packed = pack_padded_sequence(sentences, torch.tensor(batch['sentence_lengths']), batch_first=True, enforce_sorted=False)
        context, _ = self.context_encoder(packed)
        context, _ = pad_packed_sequence(context, batch_first=True)
        h = context[torch.arange(len(batch['counts']), device=context.device), batch['indices']]
        h = h.repeat_interleave(torch.tensor(batch['counts'], device=h.device), dim=0)
        a = self.path_projection(self.path_encoder(batch['path_bytes'], batch['path_lengths']))
        delta = self.output(torch.tanh(self.joint(torch.cat((h, a, h*a), dim=1)))).squeeze(1)
        return pad_sequence(list(delta.split(batch['counts'])), batch_first=True)

    def forward(self, batch):
        return batch['base'] + self.residual(batch)

