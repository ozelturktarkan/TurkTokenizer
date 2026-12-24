"""Lossless surface projections with explicit lexeme and affix identity."""
import json
from r5.lexicon import lower


def key(parts): return json.dumps(parts,ensure_ascii=False,separators=(',',':'))


def casing_variants(text):
    upper = lambda s:s.translate(str.maketrans({'i':'İ','ı':'I'})).upper()
    return sorted({text, upper(text), upper(text[:1])+text[1:]})


def project(a, raw):
    """Refuse rewritten/unalignable suffixes instead of inventing raw spans."""
    normalized = lower(a['surface'])
    if lower(raw) != normalized or len(raw) != len(normalized): return None
    if not len(a['morpheme_ids']) == len(a['record_ids']) == len(a['realization_trace']): return None
    rest = normalized; tails = []
    for rid,mid,step in reversed(list(zip(a['record_ids'],a['morpheme_ids'],a['realization_trace']))):
        suffix = lower(step['suffix'])
        if suffix:
            if not rest.endswith(suffix): return None
            rest = rest[:-len(suffix)]
        tails.append((rid,mid,suffix))
    if not rest: return None
    cursor = len(rest)
    root = raw[:cursor]
    if lower(root) != rest: return None
    result = [{'kind':'ROOT','key':key([a['lexeme_id'],root]),'surface':root,
               'lexeme_id':a['lexeme_id'],'lemma':a['lemma'],'root_pos':a['root_pos']}]
    for rid,mid,suffix in reversed(tails):
        piece = raw[cursor:cursor+len(suffix)]; cursor += len(suffix)
        if lower(piece) != suffix: return None
        result.append({'kind':'AFFIX','key':key([rid,mid,piece]),'surface':piece,'record_id':rid,'morpheme_id':mid})
    return result if cursor == len(raw) and ''.join(p['surface'] for p in result) == raw else None
