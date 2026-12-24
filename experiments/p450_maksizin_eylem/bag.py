"""K13.6 için ham metin ve mevcut yollar. Hedef adresleri ve etiketler bu katmana gelmez."""
import json
from experiments.p449_ikileme_yargi.bag import describe, window, finite_candidates, local

MODES=("near","finite","clause","joint")
LABELS=("İlk eylem adayı","Çekimli yargı","Adlaşmış yan cümle ve mastar","Sıfat-fiil ve öbek dahil")
FEATURES=("maksizin_bicimi","eylem_bagi")


def signatures(unit):
    flags,proof=describe(unit)
    paths={}
    def add(name,key):
        paths.setdefault(name,[]).append(key)
    for key in unit["keys"] if unit["complete"] else ():
        _,root,events,end=json.loads(key)
        tags=[tag for tag,_ in events]
        if key in proof["finite"] or key in proof["mood"]:
            add("çekim",key)
        if root!="VERB":
            continue
        if end=="ADV" and tags[-1:]==["CONV_MAKSIZIN"]:
            add("hedef",key)
        if end=="ADV" and any(t.startswith("CONV_") for t in tags):
            add("zarf-fiil",key)
        if end=="NOUN" and any(t.startswith(("INF_","VN_")) for t in tags):
            add("eylem adı",key)
            if tags[-1:]==["INF_MAK"]:
                add("mastar",key)
            if "VN_MA" in tags and any(t.startswith("POSS_") for t in tags) and tags[-1]=="CASE_GEN":
                add("tamlayan",key)
        if end in ("ADJ","NOUN") and any(t.startswith("PART_") for t in tags):
            add("sıfat-fiil",key)
            if "PART_AN" in tags and end=="ADJ" and tags[-1]=="PART_AN":
                add("niteleyen",key)
            if "PART_AN" in tags and end=="NOUN" and tags[-1]=="NUMBER_PL":
                add("adlaşmış",key)
            if "PART_DIK" in tags and any(t.startswith("POSS_") for t in tags):
                if end=="NOUN" and tags[-1]=="CASE_ACC":
                    add("nesne",key)
                if end=="ADJ":
                    add("iyelikli",key)
    return flags,proof,paths


def surface(raw):
    return raw.translate(str.maketrans("Iİ","ıi")).lower().endswith(("maksızın","meksizin"))


def cue(units,k,kind,keys):
    return dict(index=k,start=units[k]["start"],raw=units[k]["raw"],kind=kind,keys=sorted(set(keys)))


def options(units,attrs,proof,paths,span):
    # Karşılaştırma için önce en yakın sözlüksel eylem adayı ve P449 çekim kanıtı.
    near=None
    for k in span:
        names=("çekim","zarf-fiil","eylem adı","sıfat-fiil")
        keys=[v for name in names for v in paths[k].get(name,())]
        if keys:
            near=cue(units,k,"ilk",keys)
            break
    possible=finite_candidates(units,attrs,span)
    head,skipped,alt=local(units,attrs,span,possible)
    finite=None if head is None else cue(units,head,"çekim",proof[head]["finite"] or proof[head]["mood"])
    strong=[]
    parts=[]
    for k in span:
        if head is not None and k>head:
            break
        current=paths[k]
        before=attrs[k-1] if k>span[0] else set()
        after=attrs[k+1] if k<span[-1] else set()
        pre=paths[k-1] if k>span[0] else {}
        pause=k==span[-1] or units[k+1]["raw"]==","
        # İyelik ve hâl aynı yol üzerinde olmalı.
        if "tamlayan" in current:
            strong.append(cue(units,k,"tamlayan",current["tamlayan"]))
        if "nesne" in current and head is not None and k<head and k+1==head:
            strong.append(cue(units,k,"nesne",current["nesne"]))
        if "mastar" in current and (pause or "plain_ADP" in after):
            strong.append(cue(units,k,"mastar",current["mastar"]))
        if "iyelikli" in current and "mastar" in pre and pause:
            strong.append(cue(units,k,"iyelikli",current["iyelikli"]))
        if "adlaşmış" in current and (pause or "plain_CONJ" in after):
            parts.append(cue(units,k,"adlaşmış",current["adlaşmış"]))
        if "niteleyen" in current and not pause:
            # Önceki eylem zinciri veya nesne, ardından ad öbeği.
            left=("zarf-fiil" in pre or "object" in before)
            right=bool(after & {"plain_DET","noun","modifier"})
            if right and (left or (k==span[0] and "bare" in after)):
                parts.append(cue(units,k,"niteleyen",current["niteleyen"]))
    clause=strong[0] if strong else finite
    joint=min(strong+parts,key=lambda u:u["index"]) if strong or parts else finite
    return dict(near=near,finite=finite,clause=clause,joint=joint),dict(
        finite=possible,skipped=skipped,alternative=alt,clause=strong,participles=parts)


def scan_sentence(rules,text,units):
    attrs,proof,paths=zip(*(signatures(u) for u in units)) if units else ([],[],[])
    traces=[]
    for i,u in enumerate(units):
        if u["kind"]!="WORD" or not surface(u["raw"]):
            continue
        valid=bool(u["complete"] and u["group"] is not None and paths[i].get("hedef"))
        span,stop=window(text,units,i)
        heads,details=options(units,attrs,proof,paths,span)
        modes={}
        for m in MODES:
            w=heads[m] if valid else None
            flags=list(FEATURES) if w is not None else []
            decision=rules.review(u["address"],u["keys"],flags,source="P450 geliştirme")
            branches=[b["code"] for b in decision["branches"]]
            if decision["applied"] or branches not in ([],["K13.6"]):
                raise ValueError("K13.6 kapsamı")
            kept=decision["compatible"] if branches else []
            if branches and (not kept or set(kept)!=set(paths[i]["hedef"])):
                raise ValueError("P416 uyumlu yolları")
            modes[m]=dict(witness=w if branches else None,branches=branches,role=decision["status"],
                          compatible=kept,kept=kept or u["keys"],applied=False)
        traces.append(dict(index=i,start=u["start"],stop=stop,valid=valid,details=details,modes=modes))
    return traces
