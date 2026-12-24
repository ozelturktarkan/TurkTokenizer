"""Bağımsız karar geçişi. Yalnız sıralı P21 aday kümeleri alır."""
from collections import defaultdict
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import PERSON, lower, reading
from experiments.p443_sen_se_uzak_bas.bas import NOM, role, route, participle

MODES=("person","owner","scope","joint","context")
LABELS=("Kişi","Kişi ve rakip tamlayan","Kişi ve öbek","İki koşul birlikte","Birlikte ve ilgeç denetimi")


def kind(k):
    lemma,start,seq,end=_parse(k)
    if start==end=="PRON" and seq==("CASE_GEN",) and lower(lemma) in PERSON:
        return "pron"
    if end in NOM and seq[-1:]==("CASE_GEN",) and not reading(k).embedded:
        return "name" if end=="PROPN" else "noun"
    return None


def scope(flags,i,j,key):
    h=reading(key)
    if h.final in NOM and not h.embedded:
        return route(flags[i+1:j])
    if (j==i+2 and j+1<len(flags) and "object" in flags[i+1] and "bare" in flags[j+1]
            and not ({"finite","border","imperative"} & (flags[i+1]|flags[j+1]))
            and participle(key)):
        return "full"
    return None


def possible_postposition(seq,j):
    # İlgeç rakibi olan başın ardından belirtmeli nesne ve çekimli eylem tanığı.
    if j+2>=len(seq) or not any(_parse(k)[1:]==("ADP",(),"ADP") for k in seq[j]):
        return False
    acc=any(reading(k).final in NOM and _parse(k)[2][-1:]==("CASE_ACC",) for k in seq[j+1])
    return acc and "finite" in role(seq[j+2])


def analyze(sequence):
    out=dict(ready=False,roles=[],evidence=[],modes={m:[] for m in MODES},applied=False)
    if len(sequence)<2 or not all(sequence):
        return out
    seq=[sorted(set(keys)) for keys in sequence]
    flags=list(map(role,seq))
    out.update(ready=True,roles=[sorted(f) for f in flags])
    potential=[]
    local=defaultdict(set)
    strong=set()
    incoming=defaultdict(set)
    for i,keys in enumerate(seq):
        owners=[k for k in keys if kind(k)]
        unambiguous=bool(owners) and len(owners)==len(keys)
        for left in owners:
            typ=kind(left)
            for j in range(i+1,len(seq)):
                for right in seq[j]:
                    if reading(right).possessive not in reading(left).owners:
                        continue
                    via=scope(flags,i,j,right)
                    pair=[i,j,left,right]
                    potential.append((pair,via))
                    if via:
                        local[j].add(i)
                        if typ in ("pron","name") or unambiguous:
                            strong.add((i,j))
                        # Zincirin ortasında hem baş hem tamlayan olarak aynı yol gerekir.
                        if typ=="pron" and kind(right) in ("noun","name"):
                            incoming[j].add(right)
    for pair,via in potential:
        i,j,left,right=pair
        blockers=sorted(k for k in local[j] if i<k<j and (k,j) in strong)
        mixed=bool(incoming[i] and kind(left) in ("noun","name") and left not in incoming[i])
        adp=possible_postposition(seq,j)
        owner=not blockers and not mixed
        conditions=(True,owner,bool(via),owner and bool(via),owner and bool(via) and not adp)
        out["evidence"].append(dict(pair=pair,via=via,blockers=blockers,mixed=mixed,adp=adp))
        for mode,keep in zip(MODES,conditions,strict=True):
            if keep:
                out["modes"][mode].append(pair)
    return out
