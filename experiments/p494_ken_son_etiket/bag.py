"""Aynı gövde ve son yüzey için iki farklı -ken etiketini karşılaştır."""
import json
from collections import defaultdict

CONV="CONV_KEN"
COP="COP_WHILE"
MODES=("base","verb","reverse","both")


def family(key):
    root,pos,events,end=json.loads(key)
    if end!="ADV" or not events or events[-1][1]!="ADV" or events[-1][0] not in (CONV,COP):
        return None
    prefix=tuple(tuple(v) for v in events[:-1])
    labels=[t for t,_ in prefix]
    if pos=="VERB" and labels[-1:]==["TAM_AOR"] and all(t.startswith("VOICE_") for t in labels[:-1]):
        kind="fiil"
    elif pos in {"ADJ","NOUN","PROPN"} and all(
            t=="NUMBER_PL" or t.startswith(("POSS_","CASE_")) for t in labels):
        kind="durum"
    else:
        return None
    return (kind,root,pos,prefix,end),events[-1][0]


def signature(path,raw,tag):
    """Son ekin etiketi ve kayıt numarası dışında fiziksel dizinin tümünü tut."""
    parts=path.get("parts",[])
    reg=path.get("registry_analysis",{})
    records=reg.get("record_ids",[])
    mids=reg.get("morpheme_ids",[])
    if not (len(parts)>=2 and reg.get("lexeme_id") and records and len(records)==len(mids)):
        return None
    tail=parts[-1]
    if (tail.get("kind")!="AFFIX" or not tail.get("surface") or tail.get("record_id")!=records[-1]
            or tail.get("morpheme_id")!=tag or mids[-1]!=tag
            or "".join(p["surface"] for p in parts)!=raw):
        return None
    stem=tuple((p["kind"],p.get("key"),p["surface"]) for p in parts[:-1])
    return reg["lexeme_id"],tuple(records[:-1]),tuple(mids[:-1]),stem,tail["surface"]


def certify(raw,keys,cache):
    if not cache or not cache["complete"]:
        return False,"tam önbellek yok"
    sets=[]
    for tag in (CONV,COP):
        paths=cache["paths"].get(keys[tag],[])
        if not paths:
            return False,"fiziksel yol eksik"
        sigs={signature(p,raw,tag) for p in paths}
        if None in sigs:
            return False,"kayıt veya yüzey doğrulanamadı"
        sets.append(sigs)
    if sets[0]!=sets[1]:
        return False,"kök veya son ek öncesi farklı"
    return True,"aynı fiziksel ön dizi ve son yüzey"


def project(raw,keys,cache):
    groups=defaultdict(dict)
    for k in keys:
        entry=family(k)
        if entry:
            shape,tag=entry
            groups[shape][tag]=k
    remove={m:set() for m in MODES}
    pairs=[]
    for shape,twins in groups.items():
        kind,root,pos,prefix,_=shape
        complete=set(twins)=={CONV,COP}
        ok,reason=certify(raw,twins,cache) if complete else (False,"karşı etiket yok")
        pairs.append(dict(kind=kind,root=root,pos=pos,prefix=[list(v) for v in prefix],
                          keys=twins,complete=complete,verified=ok,reason=reason))
        if not ok:
            continue
        if kind=="fiil":
            remove["verb"].add(twins[COP])
            remove["reverse"].add(twins[CONV])
            remove["both"].add(twins[COP])
        else:
            remove["both"].add(twins[CONV])
    return dict(pairs=pairs,modes={m:[k for k in keys if k not in remove[m]] for m in MODES})
