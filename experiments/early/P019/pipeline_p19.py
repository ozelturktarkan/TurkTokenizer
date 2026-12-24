"""One proposal path used by actual runtime and supervised evaluation alike."""
from context_p19 import MORPH_KINDS
from candidates_p19 import encodable, encode_path


def propose(plan, ranker, provider, codec):
    result = {}
    for j, u in enumerate(plan.units):
        if u.kind not in MORPH_KINDS:
            continue
        raw = plan.text[u.start:u.end]; native = provider.candidates(raw)
        decision = ranker.choose(plan.words(u), u.index, native['paths'], codec)
        result[j] = {'decision': decision, 'search_complete': native['search_complete'],
            'encodable': bool(decision and encodable(decision['path'], codec)),
            'candidate_keys': sorted({p['key'] for p in native['paths']})}
    return result


def emit(plan, proposals, gate, codec):
    ids = []; spans = []
    for j, u in enumerate(plan.units):
        raw = plan.text[u.start:u.end]; p = proposals.get(j); decision = p['decision'] if p else None
        admission = gate.decide(raw, decision, p['search_complete'], p['encodable']) if p else None
        path = decision['path'] if admission and admission['accepted'] else None
        route = 'MORPH' if path is not None else 'BPE'; first = len(ids)
        encoded = encode_path(path, codec, raw) if path else codec.encode_bytes(raw.encode('utf8'))
        if route == 'BPE':
            assert all(codec.ranges['bpe'][0] <= i < codec.ranges['bpe'][1] for i in encoded)
        ids.extend(encoded)
        spans.append({'start': u.start, 'end': u.end, 'raw': raw, 'route': route,
            'reason': admission['reason'] if admission else u.kind,
            'id_start': first, 'id_end': len(ids), 'input_ids': encoded,
            'accepted_path': path, 'proposal': decision, 'admission': admission})
    assert codec.decode(ids) == plan.text
    return ids, spans
