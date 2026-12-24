"""P546'nın sonuç veren üç karşılaştırmasını aynen kullan. Kaynak veya adres girişi yok."""
from experiments.p546_ortak_baglam.baglam import Word,decide,path
from .hazirla import require


def possible(base):
    # Dondurulmuş üç dalın gerekli koşulları. Tek adayda rakip bulunamaz.
    p=path(base)
    return (p.pos=="VERB" and ("PART_DIK" in p.tags or "VOICE_PASS" in p.tags)
            or p.pos=="NOUN" and p.tags[:2]==("POSS_3_SING","CASE_LOC"))


def family(base,link):
    p,q=path(base),path(link["key"])
    if link["rule"]=="A":
        return "head"
    if link["rule"]=="C":
        if p.pos=="NOUN" and q.pos=="ADJ" and p.root!=q.root:
            return "quality"
        if p.pos==q.pos=="VERB":
            return "voice"
    return ""


def restrict(d):
    links=[]
    for item in d["links"]:
        kind=family(d["base"],item)
        if kind:
            links.append(dict(item,kind=kind))
    groups={x["kind"] for x in links}
    require(len(groups)<=1,"Üç desen ayrık olmalı")
    offers=[x for x in links if x["offer"]]
    # Diğer dalların alternatifini kullanma. P546 çatışma ertelemesini de koru.
    selected=offers[0]["key"] if len(offers)==1 and d["reason"]=="unique" else d["base"]
    reason=("no_pair" if not links else "insufficient" if not offers else
            "conflict" if selected==d["base"] else "unique")
    return dict(kind=next(iter(groups),""),links=links,reason=reason,base=d["base"],
                proposal=selected,facts=d["facts"])


def compare(surface,left,right,base,keys):
    return restrict(decide(surface,left,right,base,keys))


def final(d,encodings,original):
    result=dict(d,selected=d["base"],before_ids=original,ids=original)
    if d["proposal"]!=d["base"]:
        variants=encodings.get(d["proposal"],[])
        if not original or len(variants)!=1:
            result["reason"]="physical_defer"
        else:
            result.update(selected=d["proposal"],ids=variants[0])
    return result


def context(ctx,resolve):
    from context_p21 import MORPH_KINDS
    kinds={(u.group,u.index):u.kind for u in ctx.units if u.group is not None}
    def around(unit):
        words=ctx.words(unit)
        def get(j):
            if kinds[unit.group,j] in MORPH_KINDS:
                return resolve(words[j])
            return Word(words[j])
        i=unit.index
        left=tuple(get(j)for j in range(i-1,max(-1,i-11),-1))
        right=tuple(get(j)for j in range(i+1,min(len(words),i+16)))
        return left,right
    return around
