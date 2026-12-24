"""One proposal path used by actual runtime and supervised evaluation alike."""
from context_p22 import MORPH_KINDS
from candidates_p22 import encodable, encode_path
from boundary_p22 import boundaries


def propose(plan, ranker, provider, codec):
    ranker.bind_context(plan, provider)
    result = {}; boundary = boundaries(plan)
    for j, u in enumerate(plan.units):
        if u.kind not in MORPH_KINDS:
            continue
        raw = plan.text[u.start:u.end]; native = provider.candidates(raw)
        decision = ranker.choose(plan.words(u), u.index, native['paths'], codec)
        result[j] = {'decision': decision, 'search_complete': native['search_complete'],
            'encodable': bool(decision and encodable(decision['path'], codec)),
            'candidate_keys': sorted({p['key'] for p in native['paths']}), 'boundary': boundary[j]}
    return result


def emit(plan, proposals, gate, codec):
    ids = []; spans = []
    for j, u in enumerate(plan.units):
        raw = plan.text[u.start:u.end]; p = proposals.get(j); decision = p['decision'] if p else None
        admission = gate.decide(raw, decision, p['search_complete'], p['encodable']) if p else None
        if p and not p['boundary']['allowed']:
            admission = {'accepted': False, 'reason': p['boundary']['reason'], 'risk_score': None,
                'calibrated_probability': None}
        path = decision['path'] if admission and admission['accepted'] else None
        route = 'MORPH' if path is not None else 'BPE'; first = len(ids)
        encoded = encode_path(path, codec, raw) if path else codec.encode_bytes(raw.encode('utf8'))
        if route == 'BPE':
            assert all(codec.ranges['bpe'][0] <= i < codec.ranges['bpe'][1] for i in encoded)
        ids.extend(encoded)
        spans.append({'start': u.start, 'end': u.end, 'raw': raw, 'route': route,
            'reason': admission['reason'] if admission else u.kind,
            'id_start': first, 'id_end': len(ids), 'input_ids': encoded,
            'accepted_path': path, 'proposal': decision, 'admission': admission,
            'boundary': p['boundary'] if p else None})
    assert codec.decode(ids) == plan.text
    return ids, spans
