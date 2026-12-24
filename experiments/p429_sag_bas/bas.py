"""Ortak sağ baş gözlemi. İşlev adres, cümle kimliği veya ön beklenti almaz."""
from experiments.p420_tamlayan_turu_kisi.uyum import parse
from experiments.p418_tamlayan_tamlanan.bag import THIRD

MODES = ("ANY","NEXT","PHRASE","PRON","JOINT")


def simple(p):
    return any(p.plain(t) for t in ("ADJ","DET","NUM"))


def bridge(p):
    return simple(p) or (p.final == "ADJ" and p.events[-1:] in
                         (("WITH",),("WITHOUT",),("PART_AN",)))


def noun(p):
    # Ad başının dış katmanını sınırla. Sıfat-fiil ve sıfır türetim tek başına yetmez.
    if p.root not in ("NOUN","PROPN") or p.final != p.root:
        return False
    tail = p.events
    if tail and tail[-1].startswith("CASE_"):
        tail = tail[:-1]
    return tail in ((),("NUMBER_PL",))


def inspect(head_keys, linked, following, predicates):
    """following yalnız kesintisiz komşuları içerir. Uzaklık başa göre birden başlar."""
    head = list(map(parse,head_keys))
    pos = [p.key for p in head if p.key in linked and p.poss in THIRD]
    modifiers = [p.key for p in head if simple(p)]
    pronouns = [p.key for p in head if p.root == p.final == "PRON" and p.events == ("CASE_ACC",)]
    other_pronouns = [p.key for p in head if p.root == p.final == "PRON"
                      and p.events[-1:] == ("CASE_ACC",) and p.key not in pronouns]
    span = []
    for keys in following[:5]:
        if not keys:
            break
        span.append(list(map(parse,keys)))
    verbs = sorted({n for n in predicates if 1 <= n <= len(span)})
    frames = []
    if modifiers:
        middle = []
        for d, paths in enumerate(span[:2],1):
            if d in verbs:
                break
            nouns = [p.key for p in paths if noun(p)]
            if nouns:
                frames.append(dict(distance=d, middle=middle, nouns=nouns))
            middle = [p.key for p in paths if bridge(p)]
            if not middle:
                break
    near = bool(frames and frames[0]["distance"] == 1)
    obj = bool(pronouns and verbs)
    active = bool(pos)
    flags = dict(ANY=bool(modifiers or pronouns or other_pronouns), NEXT=near,
                 PHRASE=bool(frames), PRON=obj, JOINT=bool(frames or obj))
    flags = {m:active and v for m,v in flags.items()}
    if not active:
        role = "unlinked"
    elif frames and obj:
        role = "mixed"
    elif frames:
        role = "modifier"
    elif obj:
        role = "pronoun"
    else:
        role = "unresolved"
    return dict(possessive=pos, modifiers=modifiers, pronouns=pronouns, indirect=other_pronouns,
                frames=frames, verbs=verbs, flags=flags, role=role, selected=False)
