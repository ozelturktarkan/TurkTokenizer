"""ID-only morphology candidate scorer. No language-model/tokenization objective."""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence, pad_packed_sequence, pad_sequence


def collate(rows, device):
    paths, owners, shapes, counts, candidate_slots = [], [], [], [], []
    lengths = []
    targets = []
    offset = 0
    for row in rows:
        x = row['encoded']
        lengths.append(len(x['context_ids']))
        shapes.extend(x['shape_ids'])
        targets.append(offset+x['index'])
        for j, alternatives in enumerate(x['context_ids']):
            for path in alternatives:
                paths.append(path)
                owners.append(offset+j)
        counts.append(len(x['candidate_ids']))
        for path in x['candidate_ids']:
            candidate_slots.append(len(paths))
            paths.append(path)
            owners.append(-1)
        offset += lengths[-1]
    events = [torch.tensor(p[2],dtype=torch.long,device=device) for p in paths]
    types = [torch.tensor(p[3],dtype=torch.long,device=device) for p in paths]
    return {'root':torch.tensor([p[0] for p in paths],device=device),
            'root_pos':torch.tensor([p[1] for p in paths],device=device),
            'final_pos':torch.tensor([p[4] for p in paths],device=device),
            'events':pad_sequence(events,batch_first=True),
            'types':pad_sequence(types,batch_first=True),
            'chain_lengths':[len(p[2]) for p in paths],
            'owners':torch.tensor(owners,device=device), 'word_count':offset,
            'shapes':torch.tensor(shapes,device=device), 'sentence_lengths':lengths,
            'candidate_slots':torch.tensor(candidate_slots,device=device),
            'counts':counts, 'indices':torch.tensor([r['encoded']['index'] for r in rows],device=device),
            'gold':torch.tensor([r.get('target_index',0) for r in rows],device=device)}


class ContextSelector(nn.Module):
    def __init__(self, config, vocab):
        super().__init__()
        c = config['model']
        self.roots = nn.Embedding(config['root_capacity']+2,c['root_dim'],padding_idx=0)
        self.events = nn.Embedding(len(vocab['events'])+3,c['event_dim'],padding_idx=0)
        self.poses = nn.Embedding(len(vocab['poses'])+2,c['pos_dim'],padding_idx=0)
        self.chain = nn.GRU(c['event_dim']+c['pos_dim'],c['chain_hidden'],batch_first=True,bidirectional=True)
        self.path = nn.Linear(c['root_dim']+2*c['pos_dim']+2*c['chain_hidden'],c['path_dim'])
        self.shapes = nn.Embedding(6,c['shape_dim'])
        self.context = nn.GRU(c['path_dim']+c['shape_dim'],c['context_hidden'],batch_first=True,bidirectional=True)
        self.project = nn.Linear(2*c['context_hidden'],c['path_dim'])
        self.joint = nn.Linear(3*c['path_dim'],c['joint_hidden'])
        self.output = nn.Linear(c['joint_hidden'],1)
        nn.init.zeros_(self.output.weight)
        nn.init.zeros_(self.output.bias)

    def forward(self, b):
        x = torch.cat((self.events(b['events']),self.poses(b['types'])),dim=-1)
        _, h = self.chain(pack_padded_sequence(x,b['chain_lengths'],batch_first=True,enforce_sorted=False))
        chain = torch.cat((h[-2],h[-1]),dim=1)
        p = torch.tanh(self.path(torch.cat((self.roots(b['root']),self.poses(b['root_pos']),chain,self.poses(b['final_pos'])),dim=1)))
        valid = b['owners'] >= 0
        owners = b['owners'][valid]
        # Pool ALL analyses of each context word, never its correct label or P21 winner.
        words = p.new_zeros((b['word_count'],p.shape[-1])).index_add(0,owners,p[valid])
        denom = p.new_zeros((b['word_count'],1)).index_add(0,owners,p.new_ones((int(valid.sum().item()),1)))
        words = words/denom.clamp_min(1)
        words = torch.cat((words,self.shapes(b['shapes'])),dim=1)
        sentences = pad_sequence(list(words.split(b['sentence_lengths'])),batch_first=True)
        packed = pack_padded_sequence(sentences,b['sentence_lengths'],batch_first=True,enforce_sorted=False)
        ctx,_ = self.context(packed)
        ctx,_ = pad_packed_sequence(ctx,batch_first=True)
        h = self.project(ctx[torch.arange(len(b['counts']),device=p.device),b['indices']])
        h = h.repeat_interleave(torch.tensor(b['counts'],device=p.device),dim=0)
        a = p[b['candidate_slots']]
        scores = self.output(torch.tanh(self.joint(torch.cat((h,a,h*a),dim=1)))).squeeze(1)
        return pad_sequence(list(scores.split(b['counts'])),batch_first=True,padding_value=float('-inf'))

    def loss(self, batch):
        return nn.functional.cross_entropy(self(batch),batch['gold'])
