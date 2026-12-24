"""Yalnız P554'te açık kalmış koşul bağlarına bak. Tür ve aday yollarını sabit tut."""
from copy import deepcopy
from experiments.p554_yerel_kanit_ve_karsitlar.bag import (
    choose as previous,Word,key,path,pairs,inspect,physical,nominal,simple,inflected)

PERSONS={"AGR_1_SING","AGR_2_SING","AGR_3_SING","AGR_1_PLUR","AGR_2_PLUR","AGR_3_PLUR"}
MOVABLE={"TAM_AOR","TAM_PROG1","TAM_FUT","TAM_EVID"}


def particles(w):
    # Bir adın ek fiilinden soru parçacığına kişi taşınmaz.
    return sorted({key(p) for p in w.paths if p.root=="mi" and p.pos=="PART" and p.end=="VERB"
        and len(p.chain)==2 and p.chain[0]==("COP_PRESENT","VERB") and p.tags[-1] in PERSONS
        and p.chain[-1][1]=="-"}) if w.complete else []


def inspect_question(s,right):
    q=dict(examined=False,linked=False,particle=0,previous=0,particle_keys=[],person="",verb=[],
           finite=[],adp=[],imperative=[],why="Açık soru bağı yok")
    def stop(why):
        q["why"]=why
        return q
    if not s or s["outer"] or len(s["events"])<2:
        return q
    a,b=s["events"][-2:]
    i,j=a["offset"],b["offset"]
    if not (1<i and i+1==j and j<len(right) and right[j].raw=="?" and right[j].complete
            and not a["edge"] and b["edge"]):
        return q
    host,particle=right[i-1],right[j-1]
    if host.raw!=a["raw"] or particle.raw!=b["raw"]:
        return stop("Sınır ve komşu hizası farklı")
    q.update(examined=True,previous=i,particle=j)
    if not (host.complete and particle.complete):
        return stop("Aday taraması eksik")
    forms=particles(particle)
    finite=sorted(set(inflected(host)) & set(a["finite"]))
    adp=sorted({key(p) for p in host.paths if p.pos==p.end=="ADP" and not p.tags})
    imp=[k for k in finite if "TAM_IMP" in path(k).tags]
    q.update(particle_keys=forms,finite=finite,adp=adp,imperative=imp)
    if len(forms)!=1:
        return stop("Tek bir soru ve kişi yolu bulunamadı")
    q["person"]=path(forms[0]).tags[-1]
    if (s["boundary"]!="noktalamasız" or s["uncertain"] or s["bridges"] or
            any(not w.complete or not w.paths for w in right[:j])):
        return stop("Sınır veya bağlam belirsiz")
    if adp:
        return stop("İlgeç ve emir rakip, yüklem ertelendi" if imp else "İlgeç rakibi var")
    if imp or any("TAM_OPT" in path(k).tags for k in finite):
        return stop("Emir veya istek çekimi")
    if nominal(host):
        return stop("Ad ve yargı ayrışmadı")
    # Yalın 3. tekil işaretli gövde ile parçacıktaki kişi ayrı yollarda kalır.
    direct=sorted(set(simple(host)) & set(finite))
    if (len(direct)!=1 or direct!=finite or path(direct[0]).tags[-2] not in MOVABLE or
            path(direct[0]).tags[-1]!="AGR_3_SING"):
        return stop("Soru öncesinde tek ve uygun çekim yok")
    if s["local"] and s["local"]>=i:
        return stop("Yerel eylemle çakışan yol")
    q.update(verb=direct,linked=True)
    return stop("Çekimli fiil ile kişi taşıyan soru parçacığı aynı yargıda")


def attach(s,q):
    if not q["linked"]:
        return s
    out=deepcopy(s)
    i=q["previous"]
    out.update(outer=i,outer_keys=q["verb"],reason=q["why"])
    if not out["local"]:
        out.update(local=i,local_keys=q["verb"])
    out["events"][-2]["action"]="soru öncesi çekimli yüklem"
    out["events"][-1]["action"]="soru parçacığı ve kişi"
    return out


def choose(first,facts,left,right):
    prior=previous(first,facts,left,right)
    s=prior["scope"]
    q=inspect_question(s,right)
    scope=attach(s,q)
    link=dict(offset=s["outer"],finite_keys=s["outer_keys"]) if s else None
    # Yüklemin bulunması tek başına ad veya sıfat-fiil yönünde oy vermez.
    return dict(prior,scope=scope,previous_scope=s,base=prior["selected"],link=link,question=q,
                extra=False,decision_note="Tür sabit · "+prior["decision_note"])
