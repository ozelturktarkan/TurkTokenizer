"""Extend only the physical P21 AsIf record bridge; replay remains mandatory."""
from morphology_p11 import make_path, functional_mid, validate_analysis, project

def native_paths(a, rows, raw=None):
    """Conservative registry bridge. Multiple derivation readings stay distinct.

    Only labels for implemented transitions are bridged. Neither a source gold
    label nor the chosen UD view is used. The analysis and its codec IDs remain
    untouched. Unrepresented subtypes are explicitly outside bridge accuracy.
    """
    validate_analysis(a, rows)
    raw = a['surface'] if raw is None else raw
    parts = project(a, raw)
    if parts is None:
        return []
    normal = lambda p: 'CONJ' if p in {'CCONJ', 'SCONJ'} else 'NOUN' if p == 'NOMINALIZED' else p
    root_pos = normal(a['root_pos']); final = normal(a['output_pos'])
    states = [(root_pos, [])]
    mids = a['morpheme_ids']
    for index, (rid, mid) in enumerate(zip(a['record_ids'], mids)):
        mid = functional_mid(mids, index)
        row = rows[rid]; cls = row['class_tag']; updated = []
        for pos, events in states:
            prefix = []
            participle_possessive = (pos == 'ADJ' and final == 'ADJ' and
                                    mid.startswith('POSS_') and any(m.startswith('PART_') for m in mids[:index]))
            if pos in {'ADJ', 'NUM'} and mid.startswith(('NUMBER_', 'POSS_', 'CASE_')) and not participle_possessive:
                prefix = [('ZERO_NOUN', 'NOUN')]; pos = 'NOUN'
            if mid.startswith('COP_'):
                target = 'ADV' if mid == 'COP_WHILE' else 'VERB'
                boundary = target if pos != 'VERB' or mid in {'COP_PRESENT', 'COP_GENERAL', 'COP_WHILE'} else '-'
                updated.append((target, events + prefix + [(mid, boundary)])); continue
            if mid.startswith('VOICE_') or cls in {'ybE', 'bvE'}:
                updated.append(('VERB', events + prefix + [(mid, 'VERB')])); continue
            if row.get('p21_family') == 'asif' and mid == 'CONV_CASINA':
                targets = ['ADJ']
            elif mid.startswith('PART_'):
                targets = ['ADJ', 'NOUN']
            elif mid.startswith('CONV_'):
                targets = ['ADV']
            elif mid in {'INF_MAK', 'VN_MA', 'VN_IS'}:
                targets = ['NOUN']
            elif cls in {'atE', 'ffE', 'fiE', 'fsE', 'ifE', 'iiE', 'isE', 'kcE',
                          'sdE', 'sfE', 'siE', 'syE', 'ypE', 'zyE'}:
                targets = sorted(set(normal(p) for p in row['output_pos']
                                     if p in {'NOUN', 'NOMINALIZED', 'ADJ', 'ADV', 'VERB', 'PRON', 'NUM', 'PROPN'}))
                if cls == 'kcE': targets = [pos]
            else:
                updated.append((pos, events + prefix + [(mid, '-')])); continue
            for target in targets:
                updated.append((target, events + prefix + [(mid, target)]))
        states = updated
    # The legacy engine keeps root POS on nominal predicates. Correct that only
    # in this path representation, using an explicit copular transition.
    if any(m.startswith('COP_') and m != 'COP_WHILE' for m in mids): final = 'VERB'
    result = {}
    for pos, events in states:
        if pos != final: continue
        p = make_path(a['lemma'], root_pos, events, final,
                      analysis_id=a['analysis_id'], parts=parts,
                      subtype_scope='NOT_IN_NATIVE_BRIDGE_KEY',
                      boundary_scope='TRACE_SURFACES_VALIDATED_NOT_CORPUS_BOUNDARY_GOLD')
        result[p['key']] = p
    return list(result.values())

