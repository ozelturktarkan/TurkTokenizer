"""Shared byte word/root encoder + sentence BiLSTM + ordered typed-chain BiGRU."""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence, pad_sequence
from experiments.p152_context_selector.model import ByteEncoder, sequences
from experiments.p160_tiny_selector.policy import byte_ids, encode_path


def collate(rows, device, vocab):
    wp, wl = sequences([byte_ids(w) for r in rows for w in r['words']], device)
    paths = [encode_path(k,vocab) for r in rows for k in r['keys']]
    rp, rl = sequences([p[0] for p in paths],device)
    ep, el = sequences([p[2] for p in paths],device)
    pp, _ = sequences([p[3] for p in paths],device)
    counts = [len(r['keys']) for r in rows]
    base = torch.full((len(rows),max(counts)),float('-inf'),device=device)
    for i,r in enumerate(rows):
        base[i,:counts[i]] = torch.tensor(r['base_total'],device=device)
    return {'word_bytes':wp,'word_lengths':wl,'root_bytes':rp,'root_lengths':rl,
            'event_ids':ep,'event_pos_ids':pp,'event_lengths':el,
            'root_pos':torch.tensor([p[1] for p in paths],device=device),
            'final_pos':torch.tensor([p[4] for p in paths],device=device),
            'sentence_lengths':[len(r['words']) for r in rows], 'counts':counts,
            'indices':torch.tensor([r['index'] for r in rows],device=device), 'base':base,
            'gold':torch.tensor([r['keys'].index(r['gold_key']) if r.get('gold_key') else 0 for r in rows],device=device)}


class ChainEncoder(nn.Module):
    def __init__(self,c,vocab):
        super().__init__()
        self.events = nn.Embedding(len(vocab['events'])+2,c['event_embedding'],padding_idx=0)
        self.poses = nn.Embedding(len(vocab['poses'])+1,c['pos_embedding'],padding_idx=0)
        self.rnn = nn.GRU(c['event_embedding']+c['pos_embedding'],c['path_hidden'],batch_first=True,bidirectional=True)

    def forward(self,batch):
        x = torch.cat((self.events(batch['event_ids']),self.poses(batch['event_pos_ids'])),dim=-1)
        _,h = self.rnn(pack_padded_sequence(x,batch['event_lengths'],batch_first=True,enforce_sorted=False))
        return torch.cat((h[-2],h[-1]),dim=1)


class ContextSelector(nn.Module):
    def __init__(self,config,vocab):
        super().__init__()
        c = config['model']
        self.cap = config['residual_cap']
        self.word_encoder = ByteEncoder(c['embedding'],c['word_hidden'])
        self.context_encoder = nn.LSTM(2*c['word_hidden'],c['context_hidden'],batch_first=True,bidirectional=True)
        self.path_encoder = ChainEncoder(c,vocab)
        self.path_projection = nn.Linear(2*c['word_hidden']+2*c['pos_embedding']+2*c['path_hidden'],2*c['context_hidden'])
        self.joint = nn.Linear(6*c['context_hidden'],c['joint_hidden'])
        self.output = nn.Linear(c['joint_hidden'],1)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)

    def neural(self,batch,mode='full'):
        if mode not in ('full','context_masked','chain_zero'):
            raise ValueError('P160_UNKNOWN_DIAGNOSTIC_MODE')
        words = self.word_encoder(batch['word_bytes'],batch['word_lengths'])
        sentences = pad_sequence(list(words.split(batch['sentence_lengths'])),batch_first=True)
        if mode == 'context_masked':
            mask = torch.zeros_like(sentences[:,:,:1])
            mask[torch.arange(len(batch['counts']),device=words.device),batch['indices']] = 1
            sentences = sentences*mask
        packed = pack_padded_sequence(sentences,torch.tensor(batch['sentence_lengths']),batch_first=True,enforce_sorted=False)
        context,_ = self.context_encoder(packed)
        context,_ = pad_packed_sequence(context,batch_first=True)
        h = context[torch.arange(len(batch['counts']),device=words.device),batch['indices']]
        h = h.repeat_interleave(torch.tensor(batch['counts'],device=words.device),dim=0)
        root = self.word_encoder(batch['root_bytes'],batch['root_lengths'])
        chain = self.path_encoder(batch)
        if mode == 'chain_zero':
            chain = torch.zeros_like(chain)
        a = self.path_projection(torch.cat((root,self.path_encoder.poses(batch['root_pos']),chain,self.path_encoder.poses(batch['final_pos'])),dim=1))
        raw = self.output(torch.tanh(self.joint(torch.cat((h,a,h*a),dim=1)))).squeeze(1)
        return pad_sequence(list(raw.split(batch['counts'])),batch_first=True,padding_value=float('-inf'))

    def residual(self,batch,mode='full'):
        return self.cap*torch.tanh(self.neural(batch,mode)/self.cap)

    def forward(self,batch):
        return batch['base']+self.residual(batch)

    def loss(self,batch,weight):
        raw = self.neural(batch)
        return (nn.functional.cross_entropy(raw,batch['gold']) +
                weight*nn.functional.cross_entropy(batch['base']+self.cap*torch.tanh(raw/self.cap),batch['gold']))
