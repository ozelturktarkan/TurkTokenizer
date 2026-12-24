"""Deterministic standalone byte BPE. No normalizer, unknown ID or dependencies."""
import collections, heapq

CHUNK_BYTES = 256


def merge_pair(sequence, pair, value):
    result = []; i = 0
    while i < len(sequence):
        if i+1 < len(sequence) and (sequence[i],sequence[i+1]) == pair:
            result.append(value); i += 2
        else:
            result.append(sequence[i]); i += 1
    return tuple(result)


def train(counts, max_merges=2048, min_frequency=2):
    """Weighted adjacent-pair counts; deterministic ties, incremental updates."""
    chunks = collections.Counter()
    for raw, frequency in counts.items():
        for start in range(0,len(raw),CHUNK_BYTES):
            chunks[raw[start:start+CHUNK_BYTES]] += frequency
    words = [tuple(raw) for raw in sorted(chunks)]
    weights = [chunks[raw] for raw in sorted(chunks)]
    totals = collections.Counter(); members = collections.defaultdict(set)
    for i,word in enumerate(words):
        for pair,n in collections.Counter(zip(word,word[1:])).items():
            totals[pair] += weights[i]*n; members[pair].add(i)
    heap = [(-n,*pair) for pair,n in totals.items()]; heapq.heapify(heap)
    pieces = [bytes([i]) for i in range(256)]; merges = []
    while heap and len(merges) < max_merges:
        negative,a,b = heapq.heappop(heap); pair = (a,b); frequency = -negative
        if totals[pair] != frequency: continue
        if frequency < min_frequency: break
        new_id = len(pieces); pieces.append(pieces[a]+pieces[b]); merges.append([a,b,new_id])
        changed = set()
        for i in sorted(members[pair]):
            old = collections.Counter(zip(words[i],words[i][1:]))
            for p,n in old.items(): totals[p] -= n*weights[i]; members[p].discard(i)
            words[i] = merge_pair(words[i],pair,new_id)
            new = collections.Counter(zip(words[i],words[i][1:]))
            for p,n in new.items(): totals[p] += n*weights[i]; members[p].add(i)
            changed.update(old); changed.update(new)
        for p in changed:
            if totals[p] > 0: heapq.heappush(heap,(-totals[p],*p))
    return {'format':'R4_BYTE_BPE_1','chunk_bytes':CHUNK_BYTES,'base_bytes':256,
            'max_merges':max_merges,'min_frequency':min_frequency,
            'pieces_hex':[p.hex() for p in pieces],'merges':merges,
            'normalization':'NONE','unknown_token':None,'tie_break':'frequency_desc_then_pair_ids_asc'}


class ByteBPE:
    def __init__(self, model):
        if model['format'] != 'R4_BYTE_BPE_1' or model['chunk_bytes'] != CHUNK_BYTES:
            raise ValueError('BPE_FORMAT_MISMATCH')
        self.pieces = [bytes.fromhex(p) for p in model['pieces_hex']]
        if self.pieces[:256] != [bytes([i]) for i in range(256)]:
            raise ValueError('BPE_INCOMPLETE_BYTE_ALPHABET')
        self.rules = {}
        if len(self.pieces) != 256+len(model['merges']): raise ValueError('BPE_SIZE_MISMATCH')
        for rank,(a,b,new) in enumerate(model['merges']):
            if any(type(i) is not int for i in [a,b,new]) or new != rank+256 or not 0 <= a < new or not 0 <= b < new:
                raise ValueError('BPE_INVALID_MERGE')
            if (a,b) in self.rules or self.pieces[a]+self.pieces[b] != self.pieces[new]:
                raise ValueError('BPE_INVALID_MERGE')
            self.rules[a,b] = (rank,new)

    def _encode_chunk(self, raw):
        ids = list(raw); previous = list(range(-1,len(ids)-1)); following = list(range(1,len(ids)+1))
        live = [True]*len(ids); heap = []
        def push(i):
            if i < 0 or i >= len(ids) or not live[i]: return
            j = following[i]
            if j < len(ids) and (ids[i],ids[j]) in self.rules:
                rank,new = self.rules[ids[i],ids[j]]
                heapq.heappush(heap,(rank,i,j,ids[i],ids[j],new))
        for i in range(len(ids)): push(i)
        while heap:
            rank,i,j,a,b,new = heapq.heappop(heap)
            if not live[i] or not live[j] or following[i] != j or ids[i] != a or ids[j] != b: continue
            ids[i] = new; live[j] = False; following[i] = following[j]
            if following[j] < len(ids): previous[following[j]] = i
            push(previous[i]); push(i)
        return [value for i,value in enumerate(ids) if live[i]]

    def encode(self, raw):
        if not isinstance(raw,bytes): raise TypeError('ByteBPE expects bytes')
        return [i for start in range(0,len(raw),CHUNK_BYTES) for i in self._encode_chunk(raw[start:start+CHUNK_BYTES])]

    def decode(self, ids):
        if any(type(i) is not int or not 0 <= i < len(self.pieces) for i in ids): raise ValueError('INVALID_BPE_ID')
        return b''.join(self.pieces[i] for i in ids)
