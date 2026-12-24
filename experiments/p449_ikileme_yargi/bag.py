"""Sağ bağlam. Bu modüle yalnız ham metin ve tamamlanmış aday çözümlemeleri gelir."""
import json
from experiments.p448_genis_zaman_ikileme.bag import (
    matching, adjacent, features, context, decide, PAIR, BOUND, SIDES)

MODES=("base","local","list","joint")
LABELS=("P448","Öbek ve çekim","Açıklayıcı sıralama da var","Ad yüklemi de var")
STOPS={".","!","?",":",";","…"}
ENDING={".","!","?","…"}
MOOD={"TAM_IMP","TAM_OPT"}


def describe(u):
    # Her kanıt tek bir tam yoldan gelir. Farklı yollardaki ekler birleştirilmez.
    a=features(u)
    proof={"finite":[],"mood":[],"loc":[]}
    for key in u["keys"] if u["complete"] else ():
        _,root,chain,end=json.loads(key)
        seq=[t for t,_ in chain]
        tam={t for t in seq if t.startswith("TAM_")}
        if end=="VERB" and tam and any(t.startswith("AGR_") for t in seq):
            proof["finite" if tam-MOOD else "mood"].append(key)
            if "TAM_FUT" in tam:
                a.add("past_future" if "COP_PAST" in seq else "future")
        if end=="ADJ" and any(t.startswith("PART_") for t in seq):
            a.add("part")
            if "PART_FUT" in seq:
                a.add("future_part")
        if end in ("NOUN","PROPN") and root in ("NOUN","PROPN"):
            if not seq:
                a.add("bare")
            if "NUMBER_PL" in seq:
                a.add("plural")
            if seq[-1:]==["CASE_ACC"]:
                a.add("object")
            if seq[-1:]==["CASE_LOC"]:
                proof["loc"].append(key)
        if (end=="NOUN" and seq[-1:]==["CASE_ACC"]
                and any(t.startswith("POSS_") for t in seq)
                and any(t.startswith(("PART_","VN_")) for t in seq)):
            a.add("clause")
    if proof["loc"] and len(proof["loc"])==len(u["keys"]):
        a.add("loc_only")
    return a,proof


def window(text,units,start):
    right=[]
    for k in range(start+1,len(units)):
        v=units[k]
        if v["group"]!=units[start]["group"] or any(
                ch not in " \t" for ch in text[units[k-1]["end"]:v["start"]]):
            return right,None
        if v["raw"] in STOPS:
            return right,k
        right.append(k)
    return right,len(units)


def finite_candidates(units,attrs,span):
    return [k for k in span if "finite" in attrs[k] or
            ("mood" in attrs[k] and (k==span[-1] or units[k+1]["raw"]==","))]


def conflict(units,attrs,k,span):
    prev=attrs[k-1] if k>span[0] else set()
    flags=attrs[k]
    if "noun" in flags and "plain_DET" in prev and "finite" not in flags:
        return "belirleyici ve ad"
    if ("plural" in flags and prev & {"modifier","plain_DET"} and k<span[-1]
            and units[k+1]["kind"]=="WORD"):
        return "niteleyici ve çoğul ad"
    if "part" in flags:
        # Bir derece zarfı ve en çok iki belirleyici/niteleyici ardından ad.
        cur=k+1
        if cur<=span[-1] and "plain_ADV" in attrs[cur] and "plain_DET" not in attrs[cur]:
            cur+=1
        for _ in range(2):
            if cur>span[-1] or not attrs[cur] & {"modifier","plain_DET","plain_NUM"}:
                break
            cur+=1
        if cur>k+1 and cur<=span[-1] and "noun" in attrs[cur]:
            return "sıfat-fiil ve ad öbeği"
    return None


def local(units,attrs,span,candidates):
    skipped=[]
    for k in candidates:
        reason=conflict(units,attrs,k,span)
        if reason:
            skipped.append(dict(index=k,reason=reason))
            continue
        if ({"future","future_part"}<=attrs[k] and k<span[-1] and units[k+1]["raw"]==","):
            # İki çekimli okuma da mümkün. İkinci öğe ortak geçmişi açıkça taşıyor.
            nxt=next((v for v in candidates if v>k),None)
            if (nxt is not None and "past_future" in attrs[nxt]
                    and not any(units[i]["raw"]=="," for i in range(k+2,nxt))
                    and not conflict(units,attrs,nxt,span)):
                return nxt,skipped,k
        return k,skipped,None
    return None,skipped,None


def enumeration(text,units,attrs,left,stop):
    if stop is None or stop==len(units) or units[stop]["raw"]!=";" or len(left)<2:
        return None
    if "object" not in attrs[left[-1]] or "plain_DET" not in attrs[left[-2]]:
        return None
    right,boundary=window(text,units,stop)
    if boundary is None or (boundary<len(units) and units[boundary]["raw"] not in ENDING):
        return None
    # En az iki ayrı, iyelikli ve belirtmeli yan cümle.
    clauses=[k for k in right if "clause" in attrs[k]]
    if len(clauses)<2 or not any(units[k]["raw"]=="," or "plain_CONJ" in attrs[k]
                                 for k in range(clauses[0]+1,clauses[-1])):
        return None
    if any("finite" in attrs[k] and not attrs[k] & {"pronoun","noun","part","clause"}
           for k in right if k<clauses[-1]):
        return None
    head=right[-1]
    if head<=clauses[-1] or "finite" not in attrs[head] or conflict(units,attrs,head,right):
        return None
    return dict(stop=stop,clauses=clauses,head=head,
                embedded=head-1 if "mood" in attrs[head-1] else None)


def locative(units,attrs,span,stop):
    if stop is None or (stop<len(units) and units[stop]["raw"] not in ENDING):
        return None
    if not 3<=len(span)<=8 or units[span[0]]["raw"]!=",":
        return None
    if "bare" not in attrs[span[1]] or "loc_only" not in attrs[span[-1]]:
        return None
    for k in span[2:-1]:
        u=units[k]
        if u["kind"]=="NUMBER":
            continue
        if u["kind"]!="WORD" or not u["complete"]:
            return None
        if "modifier" not in attrs[k] and not (not u["keys"] and u["raw"][:1].isupper()):
            return None
    return span[-1]


def witness(units,proof,k,kind,alternative=None):
    if k is None:
        return None
    p=proof[k]
    keys=p["loc"] if kind=="bulunma" else p["finite"] or p["mood"]
    return dict(index=k,start=units[k]["start"],raw=units[k]["raw"],kind=kind,keys=keys,
                alternative=alternative)


def project(rules,pair,paths,role):
    # İki dal aynı karara bağlıdır. Geçerli çift yoksa hiçbir tarafta eleme yok.
    accepted=[]
    branches=[]
    if role=="zaman":
        pools=[]
        for n,u in enumerate(pair):
            flags=[PAIR,BOUND,SIDES[n]]
            t=rules.review(u["address"],u["keys"],flags,source="P449 geliştirme")
            codes=[b["code"] for b in t["branches"]]
            if codes!=["K11."+str(n+1)] or t["applied"]:
                raise ValueError("K11 dal kapsamı")
            pools.append(set(t["compatible"]))
            branches+=codes
        accepted=[p for p in paths if p[0] in pools[0] and p[1] in pools[1]]
    kept=[sorted({p[n] for p in accepted}) if accepted else u["keys"] for n,u in enumerate(pair)]
    return dict(role=role,branches=branches,accepted=accepted,kept=kept,applied=False)


def scan_sentence(rules,text,units):
    attrs,proof=zip(*(describe(u) for u in units)) if units else ([],[])
    records=[]
    for i,(a,b) in enumerate(zip(units,units[1:])):
        if not (adjacent(text,a,b) and a["complete"] and b["complete"]):
            continue
        paths=matching(a["keys"],b["keys"])
        if not paths:
            continue
        old=context(text,units,attrs,i+1)
        right,stop=window(text,units,i+1)
        candidates=finite_candidates(units,attrs,right)
        if old["predicate"]!=next(iter(candidates),None):
            raise ValueError("İlk yargı adayı")
        head,skipped,alt=local(units,attrs,right,candidates)
        bridge=enumeration(text,units,attrs,right,stop) if not candidates else None
        loc=locative(units,attrs,right,stop) if not candidates else None
        first=witness(units,proof,old["predicate"],"çekim")
        near=witness(units,proof,head,"ortak zaman" if alt is not None else "çekim",alt)
        extended=witness(units,proof,bridge["head"],"sıralama") if bridge else near
        final=witness(units,proof,loc,"bulunma") if loc is not None else extended
        modes={}
        for m,w in zip(MODES,(first,near,extended,final)):
            cue=dict(old,predicate=w["index"] if w else None)
            role=decide("joint",False,cue)
            modes[m]=dict(project(rules,(a,b),paths,role),witness=w if role=="zaman" else None)
        records.append(dict(index=i,starts=[a["start"],b["start"]],paths=paths,applied=False,
                            cue=old,stop=stop,candidates=candidates,skipped=skipped,
                            enumeration=bridge,locative=loc,modes=modes))
    return records
