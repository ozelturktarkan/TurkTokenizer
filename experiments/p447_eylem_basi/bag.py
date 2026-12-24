"""Etiketlerden bağımsız baş karşılaştırması. Arşiv adresi yalnız konumu taşır."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p446_tarz_niteleme.bag import features, trial

MODES=("first","next","rank","joint")
LABELS=("İlk karar","Sonraki eylem","Öbek ve kip","Öbek, kip ve eşitlik")
MOODS={"TAM_IMP","TAM_OPT"}


def analyze(unit):
    info={k:[] for k in ("nominal","gen","dat","bare","modifier","poss","equ","mood",
                          "finite","part","verbal","converb")}
    for key in unit["keys"]:
        _,root,seq,end=_parse(key)
        tags=set(seq)
        verbal=any(x.startswith(("PART_","VN_","CONV_")) for x in seq)
        if end in ("NOUN","PROPN","PRON") and not verbal:
            info["nominal"].append(key)
            if not seq and end=="NOUN":
                info["bare"].append(key)
            if "CASE_EQU" in tags:
                info["equ"].append(key)
            if "CASE_DAT" in tags:
                info["dat"].append(key)
            if "CASE_GEN" in tags:
                info["gen"].append(key)
            if "POSS_3_SING" in tags and "CASE_ACC" in tags:
                info["poss"].append(key)
        if end in ("ADJ","DET") and not verbal:
            info["modifier"].append(key)
        if end=="VERB" and any(k.startswith("AGR_") for k in tags):
            tams={k for k in tags if k.startswith("TAM_")}
            if tams:
                info["mood" if tams<=MOODS else "finite"].append(key)
        if end=="ADJ" and any(k.startswith("PART_") for k in tags):
            info["part"].append(key)
        if end=="NOUN" and {"VN_MA","CASE_DAT"}<=tags:
            info["verbal"].append(key)
        if end=="ADV" and any(k.startswith("CONV_") and k!="CONV_CASINA" for k in tags):
            info["converb"].append(key)
    a=features(unit)
    info["stop"]=unit["state"]!="word" or not unit["keys"] or bool(a & {"ca","conj"})
    info["manner"]="manner" in a
    return info


def event(items,k):
    a=items[k]
    # Eylem adı ve istek çekimi aynı yazımda olabilir. İki anahtarı birbirine ekleme.
    if a["verbal"] and k+1<len(items) and not items[k+1]["stop"] and items[k+1]["finite"]:
        return "verbal"
    return next((name for name in ("finite","part","converb","mood") if a[name]),None)


def bridge(items,j,k,role):
    left=items[j]
    if k==j+1:
        if left["dat"] and role in ("finite","verbal","part"):
            return "dative",[(j,"dat")]
        if left["bare"] and role=="part":
            return "object_part",[(j,"bare")]
    # İlgi + en çok iki niteleyici + üçüncü kişi iyelikli belirtili nesne.
    if (k>=j+2 and left["gen"] and role=="finite" and items[k-1]["poss"]
            and all(items[n]["modifier"] for n in range(j+1,k-1))):
        return "possessive_object",[(j,"gen"),*((n,"modifier") for n in range(j+1,k-1)),(k-1,"poss")]
    return None,[]


def compare(rules,units,items,t):
    i=t["index"]
    u=units[i]
    first=t["context"]
    positions={v["address"]:k for k,v in enumerate(units)}
    j=positions.get(t["event"])
    h=positions.get(first["linked"])
    later=[]
    choice=None
    witness=[]
    reason="unchanged"
    # Yalnız aynı cümledeki sağ eylemden sonra, en çok dört yeni konum.
    if j is not None and j>i and not items[j]["stop"]:
        for k in range(j+1,min(len(units),j+5)):
            if items[k]["stop"]:
                break
            role=event(items,k)
            if not role:
                continue
            evidence,path=bridge(items,j,k,role)
            later.append(dict(index=k,head=units[k]["address"],role=role,keys=items[k][role],
                              bridge=evidence))
            if len(later)==1 and evidence:
                choice=k
                witness=[dict(address=units[v]["address"],role=r,keys=items[v][r]) for v,r in path]
                if role=="verbal":
                    witness.append(dict(address=units[k+1]["address"],role="support",keys=items[k+1]["finite"]))
            if role in ("finite","converb") or not items[k]["nominal"]:
                break
    def attach(k,why):
        candidate=trial(rules,u,"action",units[k]["address"],why,True,True)
        return candidate if candidate["linked"] else first
    naive=first
    ranked=first
    if later and items[i]["manner"]:
        naive=attach(later[0]["index"],"next_event")
    eligible=bool(j==i+1 and items[i]["manner"] and items[j]["mood"] and not items[j]["finite"]
                  and not items[j]["stop"] and items[j]["nominal"] and h in (j,None))
    if eligible:
        if choice is not None:
            reason=later[0]["bridge"]
            ranked=attach(choice,reason)
        elif j+1==len(units) or (units[j+1]["state"]=="mark" and units[j+1]["raw"] in (".","!","?")):
            reason="terminal_mood"
            ranked=attach(j,reason)
    final=ranked
    h2=positions.get(ranked["linked"])
    if (ranked["kind"]=="noun" and h2 is not None and items[h2]["nominal"]
            and items[h2]["equ"]==items[h2]["nominal"]):
        final=trial(rules,u,None,None,"equ_only",True,True)
    return dict(index=i,event=t["event"],first_mood=items[j]["mood"] if j is not None else [],
                competing=eligible,later=later,witness=witness,reason=reason,
                modes=dict(first=first,next=naive,rank=ranked,joint=final),applied=False)


def compare_all(rules,units,base):
    items=[analyze(u) for u in units]
    return [compare(rules,units,items,t) for t in base]
