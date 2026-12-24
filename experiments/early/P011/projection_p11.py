"""Project executable stem changes while retaining the morpheme that owns them.

Only a suffix-local or root-local tail edit can be represented. An edit across
two nonempty morphemes is refused. No gold labels or vocabulary lookup enter
this projection, and the resulting variant needs a frozen vocabulary ID.
"""
from morphology_s06e_r4 import key
from r5.lexicon import lower

VERSION = 'P11-TRACE-OWNERSHIP-1'


def project(a, raw):
    target = lower(raw)
    if target != a['surface'] or len(target) != len(raw): return None
    traces = a['realization_trace']
    root = traces[0]['before'] if traces else target
    pieces = [{'kind':'ROOT','surface':root,'lexeme_id':a['lexeme_id'],
               'lemma':a['lemma'],'root_pos':a['root_pos']}]
    for rid, mid, step in zip(a['record_ids'], a['morpheme_ids'], traces):
        before = ''.join(p['surface'] for p in pieces)
        if before != step['before']: return None
        stem = step['realized_stem']
        if stem != before:
            if not step['rules']: return None
            common = 0
            while common < min(len(before),len(stem)) and before[common] == stem[common]: common += 1
            live = [i for i,p in enumerate(pieces) if p['surface']]
            owner = live[-1] if live else None
            if owner is None: return None
            start = sum(len(p['surface']) for p in pieces[:owner])
            if common < start: return None
            pieces[owner]['surface'] = stem[start:]
            pieces[owner]['realization_rules'] = list(step['rules'])
        pieces.append({'kind':'AFFIX','record_id':rid,'morpheme_id':mid,'surface':step['suffix']})
    if ''.join(p['surface'] for p in pieces) != target or not pieces[0]['surface']: return None
    cursor = 0
    for piece in pieces:
        size = len(piece['surface']); piece['surface'] = raw[cursor:cursor+size]; cursor += size
        piece['key'] = key([piece['lexeme_id'],piece['surface']] if piece['kind']=='ROOT'
                           else [piece['record_id'],piece['morpheme_id'],piece['surface']])
    return pieces if cursor == len(raw) else None
