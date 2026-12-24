"""Tek karar girişi. Yalnız cümleler, grup sınırları ve P21 adayları görünür."""
from experiments.p488_ken_aktarim.bag import evaluate as chain
from experiments.p489_dort_baglam.bag import decide as inflected
from experiments.p490_varlik_hareket.bag import evaluate as nearby, target, defer, result, EXIST, ARRIVE
from experiments.p491_varlik_baglari.bag import evaluate as phrase, span, case, final, noun, word, bare_name
from experiments.p492_varlik_kapsami.bag import evaluate as scope, DAT, CHECK

ADJECTIVES={"aykırı","uygun","özgü","ilişkin","dair","benzer","bağlı","karşıt"}


def modifier_object(seq,i):
    """Yönelme isteyen sıfat + bir + ad. İkinci bir yönelmeyi gizleme."""
    left=list(span(seq,i,-1))
    if len(left)<4:
        return False
    head,det,adj,complement=left[:4]
    return (noun(head) and word(det)=="bir" and final(det,"DET","NUM")
            and word(adj) in ADJECTIVES and final(adj,"ADJ") and case(complement,"CASE_DAT")
            and sum(case(v,"CASE_DAT") for v in left)==1)


def resolve(votes,unbound=False,weak=""):
    """İki farklı yol kümesi yarışırsa sırayla gelen ilkini kabul etme."""
    active=[d for d in votes if d["paths"]]
    if len({(d["kind"],frozenset(d["paths"])) for d in active})>1:
        return defer("bağlam kuralları farklı yollar öneriyor"),"çelişki"
    if unbound:
        return defer("yönelme henüz bir öbeğe bağlanamadı"),"yönelme"
    if not active:
        return defer(weak or "bağlam yetersiz"),"ertele"
    reasons=dict.fromkeys(d["reason"] for d in active)
    return result(active[0]["kind"]," / ".join(reasons),active[0]["paths"]),"ortak"


def var_decision(seq,i):
    near=nearby(seq,i)["full"]
    middle=phrase(seq,i)
    wide=scope(seq,i)
    # Ad ve sıfat okumaları ayrı P21 yolları olarak kalır.
    stages={"yakın":near,"öbek":middle["decision"],"kapsam":wide["decision"]}
    original=dict(stages)
    flags=[]
    if wide["warnings"]:
        flags.extend(wide["warnings"])
        if CHECK in wide["evidence"]:
            stages["öbek"]=defer("gerekçeyi kapsam kuralı yeniden değerlendirdi")
    unbound=middle["blocked"] or wide["blocked"]
    if unbound and DAT in wide["evidence"] and wide["decision"]["kind"]==EXIST:
        if near["kind"]==ARRIVE and i and bare_name(seq[i-1]) and case(seq[i-1],"CASE_DAT"):
            stages["yakın"]=defer("yalın özel adı destekleyen bulunma ve bir öbeği")
        flags.append("iç yapıya bağlı yönelme")
        unbound=False
    elif unbound and near["kind"]==EXIST and modifier_object(seq,i):
        flags.append("sıfatın yönelme tümleci")
        stages["yakın"]=result(EXIST,"yönelme isteyen sıfat, bir ve ad",near["paths"])
        unbound=False
    decision,rule=resolve(stages.values(),unbound,wide["diagnostic"])
    return dict(decision=decision,rule=rule,signals=stages,initial=original,flags=flags,diagnostic=wide["diagnostic"])


def decide(seq,i,history=(),following=()):
    if target(seq[i]):
        # Kararsızlıktan sonra genel geçmiş zaman kuralına dönülmez.
        probe=var_decision(seq,i)
        old=inflected(seq,i,history)
        return dict(probe,route="var",general=old,head=None)
    older,proof=chain(seq,i,following)
    contextual=older["both"]
    general=inflected(seq,i,history)
    if contextual["paths"]:
        decision,rule=contextual,"zincir"
    else:
        decision=general
        rule="çekim ve öbek" if general["paths"] else "ertele"
    mismatch=bool(contextual["paths"] and general["paths"] and set(contextual["paths"])!=set(general["paths"]))
    return dict(decision=decision,rule=rule,route="genel",signals={"zincir":contextual},general=general,
                flags=["farklı genel öneri"] if mismatch else [],diagnostic="",head=proof)
