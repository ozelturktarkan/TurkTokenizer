"""Tamamlanmış P436 ve P502 kayıtları için ölçüm tanımları. Karar üretmez."""
from collections import defaultdict
from itertools import combinations
import json

GROUPS=("disarida","bilinen","ayni_yol","yeni_cekim","diger_yeni_yol","yeni_tur",
        "yeni_kok_sozluk","yeni_kok_baska_tur","yeni_kok_yok")
FAMILY=("kaynak","hedef","yalniz_aday","yeni")
CHAIN=("yalin","zincir_yeni","desen_yeni","desen_bilinen")
FIELDS=("document","signature","old","folded")
MODES=("yuzey","bicim","ortak","yol")


def overlap(sentences):
    roles=defaultdict(list)
    for row in sentences:
        if row["group"]!=-1:
            roles[row["role"]].append(row)
    return {a+"+"+b:{f:sorted({s[f] for s in roles[a]} & {s[f] for s in roles[b]}) for f in FIELDS}
            for a,b in combinations(sorted(roles),2)}


def parts(key):
    _,pos,events,end=json.loads(key)
    return pos,tuple(tuple(p) for p in events),end


def tags(shape):
    return tuple(e for e,_ in shape[1])


def family(v):
    if v["reference"]["lemma"]:
        return "kaynak"
    if v["positive"]["lemma"]:
        return "hedef"
    return "yalniz_aday" if v["pool"]["lemma"] else "yeni"


def chain(shape,chains,known):
    t=tags(shape)
    if not t:
        return "yalin"
    if t not in chains:
        return "zincir_yeni"
    return "desen_bilinen" if known else "desen_yeni"


def group(v,shape):
    if not v["comparable"]:
        return "disarida"
    if v["surface"]!="new":
        return "bilinen"
    ref=v["reference"]
    if not ref["lemma"]:
        return {"typed":"yeni_kok_sozluk","other_pos":"yeni_kok_baska_tur","missing":"yeni_kok_yok"}[v["lexicon"]]
    if not ref["typed"]:
        return "yeni_tur"
    if ref["path"]:
        return "ayni_yol"
    # Dar çekim tanımı. Türetim ve tür değiştiren ekler ayrı tutulur.
    t=tags(shape)
    if t and shape[0]==shape[2] and all(e.startswith(("NUMBER_","POSS_","CASE_","TAM_","AGR_","POLARITY_"))
                                        and target=="-" for e,target in shape[1]):
        return "yeni_cekim"
    return "diger_yeni_yol"


def narrow(v):
    return (v["comparable"] and v["surface"]=="new" and family(v)=="yeni" and
            v["lexicon"]=="typed" and v["inflected"] and v["pos"]!="PROPN" and v["positive"]["shape"])


def effect(r,vote,keys):
    """İlk alan aday sayısı, çelişki için -1. İkinci alan kaynak desteği."""
    if vote["conflict"]:
        if vote["paths"]:
            raise ValueError("Çelişkide aday")
        return [-1,False,"ertele"]
    paths=[keys[j] for j in vote["paths"]]
    hit=r["status"] in ("unique","multiple") and r["gold_key"] in paths
    change="yok"
    if len(paths)==1 and r["status"] in ("unique","multiple") and r["selector"] in ("match","different"):
        if r["selector"]=="match":
            change="koru" if hit else "boz"
        else:
            change="duzelt" if hit else "yanlis"
    return [len(paths),hit,change]
