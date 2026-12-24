"""K08.1–4. Karar yalnız ham cümle sırasına, sınırlara ve tam P21 yollarına bakar."""
from collections import defaultdict
import json

MODES=("ending","local","parallel","joint")
LABELS=("Sonda emir varsayımı","Yerel öbek","Paralel işlem dahil","Açıklama dahil")
FLAGS={
    "K08.1":["islem_adi_bagi","paralel_gorev_veya_aciklama"],
    "K08.2":["ad_basi_var","eylem_adi_belirten"],
    "K08.3":["hedef_komut_yuklemi","yasak_hedef_eylemde"],
    "K08.4":["islem_adi_bagi","olumsuzluk_hedef_fiilde"],
}
BREAKS=(".",",","!","?",":",";","…")
POSS_PREFIX="POSS_"


def forms(u):
    # Bir özellikte gereken bütün olaylar aynı anahtarda bulunur.
    found=defaultdict(list)
    if not u["complete"] or u["kind"]!="WORD":
        return {}
    for key in u["keys"]:
        stem,root,path,end=json.loads(key)
        seq=[t for t,_ in path]
        neg="POLARITY_NEG" in seq
        if end=="VERB" and seq[-3:-1]==["POLARITY_NEG","TAM_IMP"] and seq[-1] in ("AGR_2_SING","AGR_2_PLUR"):
            found["ban"].append(key)
            if seq[-1]=="AGR_2_PLUR":
                found["plural"].append(key)
        if end=="NOUN" and "VN_MA" in seq:
            if seq[-1]=="VN_MA" and not neg:
                found["name"].append(key)
            if any(seq[i:i+2]==["POLARITY_NEG","VN_MA"] for i in range(len(seq)-1)):
                found["negative"].append(key)
                if seq[-1]=="POSS_3_SING":
                    found["negative_poss"].append(key)
            found["action"].append(key)
        if end in ("NOUN","PROPN","PRON"):
            if seq[-1:]==["CASE_GEN"]:
                found["gen"].append(key)
            if seq[-1:]==["CASE_ACC"]:
                found["acc"].append(key)
        if root in ("NOUN","PROPN") and end in ("NOUN","PROPN") and not any(
                t.startswith(("VN_","PART_","CONV_")) for t in seq):
            found["noun"].append(key)
            if any(t.startswith(POSS_PREFIX) for t in seq):
                found["poss"].append(key)
        if end=="DET" and not seq:
            found["det"].append(key)
        if end=="ADP" and not seq:
            found["post"].append(key)
        if root=="VERB" and end=="VERB" and any(t.startswith("TAM_") for t in seq) and any(
                t.startswith("AGR_") for t in seq):
            if stem in ("yap","et") and not neg and "TAM_IMP" not in seq:
                found["light"].append(key)
            if "VOICE_PASS" in seq and not neg and "TAM_AOR" in seq:
                found["definition"].append(key)
        if neg and any(t.startswith("PART_") for t in seq) and end in ("NOUN","ADJ"):
            found["neg_part"].append(key)
            if "PART_DIK" in seq and seq[-1]=="CASE_ACC":
                found["embedded"].append(key)
    return dict(found)


def stems(keys):
    return {json.loads(k)[0] for k in keys}


def adjacent(x,i,j):
    seq=x["units"]
    if i<0 or j>=len(seq) or j!=i+1:
        return False
    u,v=seq[i],seq[j]
    gap=x["text"][u["end"]:v["start"]]
    return (u["group"] is not None and u["group"]==v["group"] and u["index"] is not None
            and v["index"]==u["index"]+1 and all(ch in " \t" for ch in gap))


def ending(x,i):
    seq=x["units"]
    return i==len(seq)-1 or (adjacent(x,i,i+1) and seq[i+1]["raw"] in (".","!"))


def warning(x,i):
    while adjacent(x,i-1,i):
        i-=1
        u=x["units"][i]
        if u["raw"] in BREAKS:
            break
        if u["kind"]=="WORD" and u["raw"].replace("I","ı").lower()=="sakın":
            return True
    return False


def point(x,i,keys):
    u=x["units"][i]
    return dict(code=x["code"],index=i,start=u["start"],raw=u["raw"],keys=sorted(set(keys)))


def common_nouns(x,i):
    pool=set()
    while adjacent(x,i-1,i):
        i-=1
        if x["units"][i]["raw"] in BREAKS:
            break
        pool.update(stems(x["features"][i].get("noun",[])))
    return pool


def context_links(x,i,docs):
    f=x["features"]
    if "name" not in f[i] or not ending(x,i) or not adjacent(x,i-1,i) or "acc" not in f[i-1]:
        return []
    out=[]
    nouns=common_nouns(x,i)
    roots=stems(f[i]["name"])
    for y in docs:
        if x["doc"]!=y["doc"]:
            continue
        gap=y["order"]-x["order"]
        if gap==1:
            for j,g in enumerate(y["features"]):
                if "name" not in g or not ending(y,j):
                    continue
                shared=sorted(nouns & common_nouns(y,j))
                if shared:
                    out.append(dict(role="K08.1",reason="paralel",anchor=point(y,j,g["name"]),
                                    evidence=point(x,i-1,f[i-1]["acc"]),shared=shared))
        if gap>=0 or "embedded" not in f[i-1] or not adjacent(x,i-2,i-1):
            continue
        # Olumsuz yan cümlenin özelliğini hedef fiile aktarma.
        left=stems(f[i-2].get("noun",[]))
        negroots=stems(f[i-1]["embedded"])
        if not left:
            continue
        for j,g in enumerate(y["features"]):
            matches=[k for k in g.get("definition",[]) if json.loads(k)[0] in roots]
            if not matches or not ending(y,j):
                continue
            for k in range(1,j):
                support=[v for v in y["features"][k].get("neg_part",[]) if json.loads(v)[0] in negroots]
                repeated=left & stems(y["features"][k-1].get("noun",[]))
                if (support and repeated and all(adjacent(y,l,l+1) and y["units"][l]["raw"] not in (".","!","?",";",":")
                                                 for l in range(k-1,j))):
                    out.append(dict(role="K08.1",reason="açıklama",anchor=point(y,j,matches),
                                    evidence=point(x,i-1,f[i-1]["embedded"]),parallel=point(y,k,support),
                                    shared=sorted(repeated)))
    return out


def choices(x,i,docs):
    attrs=x["features"]
    u=attrs[i]
    left=attrs[i-1] if adjacent(x,i-1,i) else {}
    right=attrs[i+1] if adjacent(x,i,i+1) else {}
    local=[]
    basic=[]
    if "ban" in u and ending(x,i):
        basic.append(dict(role="K08.3",reason="son",anchor=point(x,i,u["ban"])))
        if "plural" in u or warning(x,i):
            local.append(dict(role="K08.3",reason="çoğul hitap" if "plural" in u else "açık uyarı",
                              anchor=point(x,i,u.get("plural",u["ban"]))))
    if "name" in u and "poss" in right:
        local.append(dict(role="K08.2",reason="iyelikli ad",anchor=point(x,i+1,right["poss"])))
    if "negative_poss" in u and "gen" in left and "post" in right:
        local.append(dict(role="K08.4",reason="ilgi, iyelik ve ilgeç",anchor=point(x,i+1,right["post"]),
                          evidence=point(x,i-1,left["gen"])))
    if "name" in u and "det" in left and "light" in right:
        # P416 K08.1 ayrıca paralel görev veya açıklama arıyor.
        local.append(dict(role="object",reason="belirleyici ve destek fiili",anchor=point(x,i+1,right["light"])))
    remote=context_links(x,i,docs)
    return dict(ending=basic,local=local,parallel=local+[r for r in remote if r["reason"]=="paralel"],
                joint=local+remote)


def decision(rules,x,i,links):
    u=x["units"][i]
    f=x["features"][i]
    roles={v["role"] for v in links}
    # Birden fazla farklı dayanak varsa tek bir bağlantıyı zorlamıyoruz.
    role=next(iter(roles)) if len(roles)==1 and len(links)==1 else "defer"
    flags=FLAGS.get(role,[])
    result=rules.review(u["address"],u["keys"],flags,source="P451 geliştirme")
    branches=[b["code"] for b in result["branches"]]
    if result["applied"] or branches!=([role] if flags else []):
        raise ValueError("K08 dalı ve işaretler")
    compatible=result["compatible"]
    allowed={"K08.1":"name","K08.2":"name","object":"name","K08.3":"ban","K08.4":"negative_poss"}
    evidence=f.get(allowed.get(role),[])
    if role=="K08.3":
        evidence=links[0]["anchor"]["keys"]
    supported=sorted(set(evidence)&set(compatible)) if branches else list(evidence)
    if role!="defer" and not supported:
        raise ValueError("Destekleyici tam yol yok")
    return dict(role=role,branches=branches,links=links,compatible=compatible,supported=supported,
                kept=compatible if branches else u["keys"],applied=False)


def scan_document(rules,docs):
    for x in docs:
        x["features"]=[forms(u) for u in x["units"]]
    for x in docs:
        traces=[]
        for i,u in enumerate(x["units"]):
            f=x["features"][i]
            if u["group"] is None or not ("action" in f or "ban" in f):
                continue
            variants=choices(x,i,docs)
            modes={m:decision(rules,x,i,variants[m]) for m in MODES}
            traces.append(dict(index=i,start=u["start"],modes=modes))
        yield dict(code=x["code"],units=x["units"],traces=traces)
