"""Bağ ve tür kararlarına yalnız ham komşuları, adayları ve başlangıç seçimini ver."""
from experiments.p551_sayi_obegi_ve_yuklem.bag import (
    choose as frozen,Word,path,inspect,physical,pair_for,pairs,key,predicates,nominal,numeric,DASH)

CLOSE={".","!","?","…",";",":",")","]","”","»",'"'}
PART={"PART_DIK","PART_FUT","VN_MA"}
PRED_COP={"COP_PAST","COP_EVID","COP_COND"}
WINDOW=32


def inflected(w):
    # Ek fiilli ad ve sıfatlar da yargı kurabilir. Başka bir yoldan kişi ödünç alınmaz.
    if not w.complete:
        return []
    return sorted(set(predicates(w))|{key(t) for t in w.paths if
        t.pos in ("NOUN","ADJ","PRON","PROPN") and t.end=="VERB" and
        set(t.tags)&PRED_COP and any(s.startswith("AGR_") for s in t.tags)})


def inner(w):
    return sorted({key(t) for t in w.paths if t.pos=="VERB" and t.end in ("ADJ","NOUN") and
        set(t.tags)&PART and any(s.startswith("POSS_") for s in t.tags)}) if w.complete else []


def comma_bridge(w):
    return bool(inner(w)) or (w.complete and any(t.end in ("ADV","ADP") for t in w.paths))


def evidence(left,right,prior):
    # Sağ konumlar bir tabanlı. Eski aramanın sayı ve sınır kanıtını sakla.
    result=dict(local=0,outer=0,local_keys=[],outer_keys=[],events=[],reason="",strong=False,
                boundary=prior["boundary"],bridges=0,uncertain=False)
    def finish(reason):
        result["reason"]=reason
        return result
    if prior["boundary"]=="tek tire":
        return finish("Tireler eşleşmedi")
    start=2 if prior["boundary"]in ("virgül","çift tire") else 1
    if prior["boundary"]=="çift tire" and not (left and left[0].raw==right[1].raw):
        return finish("Sol sınır yok")
    local_open=True
    limit=min(WINDOW,len(right))
    for j in range(start,limit):
        w=right[j]
        raw=w.raw
        if raw in CLOSE:
            return finish("Cümle veya alıntı sınırı")
        if raw==",":
            if j==start or not comma_bridge(right[j-1]):
                return finish("Bağımsız virgül sınırı")
            local_open=False
            result["bridges"]+=1
            continue
        if raw in DASH:
            if not (j>start and j+1<limit and right[j-1].raw[:1].isupper() and right[j+1].raw[:1].isupper()):
                return finish("Ara söz sınırı")
            continue
        if not w.complete:
            return finish("Eksik aday araması")
        if not any(ch.isalnum() for ch in raw):
            return finish("Diğer noktalama")
        if not w.paths and not w.form[:1].isdecimal():
            result["uncertain"]=True
        i=j+1
        nxt=right[i] if i<len(right) else None
        end=(nxt is None and len(right)<WINDOW) or (nxt is not None and nxt.raw in CLOSE|{","})
        f=inflected(w)
        e=inner(w)
        event=dict(offset=i,raw=raw,finite=f,inner=e,edge=end,action="ara sözcük")
        result["events"].append(event)
        if numeric(w) and prior["offset"]!=i:
            event["action"]="sayı adayı"
            continue
        if f and end:
            if nominal(w) and prior["offset"]!=i:
                event["action"]="ad ve fiil rakip"
                return finish("Son konumda ad ve fiil ayrışmadı")
            event["action"]="çekimli yüklem"
            result.update(outer=i,outer_keys=f)
            if not result["local"]:
                result.update(local=i,local_keys=f)
            result["strong"]=bool(result["local"]==i and prior["boundary"]=="virgül" and
                not result["uncertain"] and not result["bridges"] and not nominal(w))
            return finish("Yargı sınırında çekimli yol")
        if e and local_open and not result["local"]:
            # Nesne durumundaki fiilimsinin ardından bir başka iyelikli fiilimsi gelebilir.
            governed=bool(nxt and inner(nxt) and any("CASE_ACC" in path(v).tags for v in e))
            if governed:
                event["action"]="sonraki fiilimsinin olası nesnesi"
            else:
                event["action"]="yerel eylem"
                result.update(local=i,local_keys=e)
        elif f:
            event["action"]="yargı sınırında olmayan çekim"
        elif e:
            event["action"]="diğer fiilimsi"
    return finish("Açık çekimli yüklem yok" if limit<WINDOW else "Sağ pencere doldu")


def choose(first,facts,left,right):
    old=frozen(first,facts,left,right[:15])
    link=old["link"]
    out=dict(old,base=old["selected"],scope=None)
    if link is None:
        return out
    trace=evidence(left,right,link)
    allowed=trace["strong"] and not old["root_guard"]
    pair=pair_for(first,facts["pool"])
    # Yerel veya uzak bir yüklemin varlığı kendi başına türü değiştirmez.
    out.update(scope=trace,allowed=allowed,selected=pair[0] if allowed else first,
        evidence=dict(old["evidence"],strong=trace["strong"],why=trace["reason"],
                      via=[right[trace["outer"]-1].raw] if trace["outer"] else []))
    return out
