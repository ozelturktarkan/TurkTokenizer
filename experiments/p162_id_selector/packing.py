"""Pure host-side padding; identical path order and multiplicity to P162-R0."""


def batch_lists(rows):
    paths, owners, shapes, counts, slots = [], [], [], [], []
    lengths, indices, gold = [], [], []
    offset = 0
    for row in rows:
        x = row['encoded']
        length = len(x['context_ids'])
        if not length or len(x['shape_ids']) != length or not 0 <= x['index'] < length:
            raise ValueError('P162_INVALID_ENCODED_CONTEXT')
        lengths.append(length)
        shapes.extend(x['shape_ids'])
        indices.append(x['index'])
        gold.append(row.get('target_index',0))
        for j, alternatives in enumerate(x['context_ids']):
            for path in alternatives:
                paths.append(path)
                owners.append(offset+j)
        counts.append(len(x['candidate_ids']))
        if not counts[-1] or not 0 <= gold[-1] < counts[-1]:
            raise ValueError('P162_INVALID_ENCODED_CANDIDATES')
        for path in x['candidate_ids']:
            slots.append(len(paths))
            paths.append(path)
            owners.append(-1)
        offset += length
    if not paths:
        raise ValueError('P162_EMPTY_BATCH')
    chain_lengths = [len(p[2]) for p in paths]
    if any(not n or n != len(p[3]) for n,p in zip(chain_lengths,paths)):
        raise ValueError('P162_INVALID_ENCODED_CHAIN')
    width = max(chain_lengths)
    # Build two complete padded matrices BEFORE copying anything to the GPU.
    return {'root':[p[0] for p in paths], 'root_pos':[p[1] for p in paths],
            'final_pos':[p[4] for p in paths],
            'events':[list(p[2])+[0]*(width-n) for p,n in zip(paths,chain_lengths)],
            'types':[list(p[3])+[0]*(width-n) for p,n in zip(paths,chain_lengths)],
            'chain_lengths':chain_lengths, 'owners':owners, 'word_count':offset,
            'shapes':shapes, 'sentence_lengths':lengths, 'candidate_slots':slots,
            'counts':counts,'indices':indices,'gold':gold}


TENSOR_FIELDS = ('root','root_pos','final_pos','events','types','owners','shapes','candidate_slots','indices','gold')
