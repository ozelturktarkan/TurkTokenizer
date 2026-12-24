"""İki olası fiili aynı kök ve ek zinciriyle eşleştir. Kaynak etiketlerini okuma."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse, _opposites
import json

MODES=("common","pair","event","joint")
LABELS=("Tüm adaylar","Eşleşen yollar","Sağdaki yargı","Yargı ve öbek görevi")
PAIR="ayni_tabanli_karsit_cift"
BOUND="ortak_zaman_siniri"
SIDES=("ilk_oge","ikinci_oge")
TAIL=[["TAM_AOR","-"],["AGR_3_SING","-"]]
NEG=["POLARITY_NEG","-"]


def signature(key,negative):
    stem,root,events,end=json.loads(key)
    tail=([NEG] if negative else [])+TAIL
    if root!="VERB" or end!="VERB" or events[-len(tail):]!=tail:
        return None
    chain=events[:-len(tail)]
    if any(e[0]=="POLARITY_NEG" for e in chain):
        return None
    # Türetim etiketleri kadar hedef türleri ve sıraları da eşit olmalı.
    return stem,tuple(map(tuple,chain))


def matching(left,right):
    by={}
    for key in right:
        value=signature(key,True)
        if value is not None:
            by.setdefault(value,[]).append(key)
    return sorted([[a,b] for a in left for b in by.get(signature(a,False),[])])


def adjacent(text,a,b):
    gap=text[a["end"]:b["start"]]
    return (a["kind"]==b["kind"]=="WORD" and a["group"] is not None and a["group"]==b["group"]
            and a["index"] is not None and b["index"]==a["index"]+1
            and bool(gap) and all(x in " \t" for x in gap))


def features(u):
    result=set()
    if not u["complete"]:
        return result
    for key in u["keys"]:
        _,root,seq,end=_parse(key)
        if not seq and root==end:
            result.add("plain_"+end)
        if end in ("NOUN","PROPN") and root in ("NOUN","PROPN") and not any(
                x.startswith(("PART_","VN_","CONV_")) for x in seq):
            result.add("noun")
        if end=="PRON":
            result.add("pronoun")
        if end=="ADJ" and not any(x.startswith("PART_") for x in seq):
            result.add("modifier")
        if end=="VERB" and any(e.startswith("AGR_") for e in seq):
            tense={e for e in seq if e.startswith("TAM_")}
            if tense-{"TAM_IMP","TAM_OPT"}:
                result.add("finite")
            elif tense:
                result.add("mood")
    return result


def context(text,units,attrs,j):
    # j olumsuz üyenin konumu. Grup, satır ve cümle sınırlarını aşma.
    right=[]
    for k in range(j+1,len(units)):
        v=units[k]
        gap=text[units[k-1]["end"]:v["start"]]
        if (v["group"]!=units[j]["group"] or any(ch not in " \t" for ch in gap)
                or v["raw"] in (".","!","?",":",";","…")):
            break
        right.append(k)
    predicate=None
    for n,k in enumerate(right):
        if "finite" in attrs[k] or ("mood" in attrs[k] and
                (n==len(right)-1 or units[right[n+1]]["raw"]==",")):
            predicate=k
            break
    # İki yalın sıfat okuması ve hemen sonrasında ad öbeği. Zamir rakibi varsa bağ kurma.
    head=None
    if all("plain_ADJ" in attrs[k] for k in (j-1,j)):
        for k in right[:3]:
            if "pronoun" in attrs[k]:
                break
            if "noun" in attrs[k]:
                head=k
                break
            if "modifier" not in attrs[k]:
                break
    return dict(predicate=predicate,nominal=head,conjunction="plain_CONJ" in attrs[j-1])


def decide(mode,common,cue):
    if mode=="common" and not common:
        return "defer"
    if mode=="joint":
        if cue["conjunction"] and cue["nominal"] is not None:
            return "defer"
        if cue["conjunction"]:
            return "tarz"
        if cue["nominal"] is not None:
            return "sıfat"
    if mode in ("joint","event") and cue["predicate"] is None:
        return "defer"
    return "zaman"


def project(rules,pair,paths,role):
    # İki dal aynı karara bağlıdır. Geçerli çift yoksa hiçbir tarafta eleme yok.
    accepted=[]
    branches=[]
    if role=="zaman":
        pools=[]
        for n,u in enumerate(pair):
            flags=[PAIR,BOUND,SIDES[n]]
            t=rules.review(u["address"],u["keys"],flags,source="P448 geliştirme")
            codes=[b["code"] for b in t["branches"]]
            if codes!=["K11."+str(n+1)] or t["applied"]:
                raise ValueError("K11 dal kapsamı")
            pools.append(set(t["compatible"]))
            branches+=codes
        accepted=[p for p in paths if p[0] in pools[0] and p[1] in pools[1]]
    kept=[sorted({p[n] for p in accepted}) if accepted else u["keys"] for n,u in enumerate(pair)]
    return dict(role=role,branches=branches,accepted=accepted,kept=kept,applied=False)


def scan_sentence(rules,text,units):
    attrs=[features(u) for u in units]
    records=[]
    for i,(a,b) in enumerate(zip(units,units[1:])):
        if not adjacent(text,a,b) or not (a["complete"] and b["complete"]):
            continue
        paths=matching(a["keys"],b["keys"])
        if not paths:
            continue
        common=_opposites([_parse(k) for k in a["keys"]],[_parse(k) for k in b["keys"]])
        cue=context(text,units,attrs,i+1)
        modes={m:project(rules,(a,b),paths,decide(m,common,cue)) for m in MODES}
        records.append(dict(index=i,starts=[a["start"],b["start"]],paths=paths,common=common,
                            cue=cue,modes=modes,applied=False))
    return records
