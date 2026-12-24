"""K03.3 için etiket, hedef yazımı ve adres listesi gerektirmeyen aday karşılaştırması."""
from collections import defaultdict
from experiments.p455_iyelik_belirtme.bag import choices, lower, unpack, nominal, link
from .hazirla import require

FLAGS = ("tur_bildiren_yalin_ad", "birlesik_adi_bitiren_bas")
MODES = ("bicim", "sinir", "ortak", "tekrar")
THIRD = {"POSS_3_SING", "POSS_3_PLUR"}
CASES = {"CASE_GEN","CASE_LOC","CASE_DAT","CASE_ABL","CASE_ACC","CASE_INS"}


def good(u, blocked):
    return u["word"] and u["complete"] and bool(u["keys"]) and u["address"] not in blocked


def describe(key):
    """Aynı anahtarda ad + [çoğul] + üçüncü kişi + [hâl] + [bulunma sonrası ki]."""
    root,kind,tags,end = unpack(key)
    if kind!="NOUN":
        return None
    if tags[:1]==("NUMBER_PL",):
        tags=tags[1:]
    if not tags or tags[0] not in THIRD:
        return None
    tail=tags[1:]
    if not tail and end=="NOUN":
        return lower(root),"yalin"
    if len(tail)==1 and tail[0] in CASES and end=="NOUN":
        return lower(root),tail[0]
    if len(tail)==2 and tail[0]=="CASE_LOC" and (tail[1],end) in (
            ("REL_KI_ADJ","ADJ"),("REL_KI_PRON","PRON")):
        return lower(root),tail[0]
    return None


def modifiers(u):
    noun,adj,gen,other=[],[],[],[]
    for k,_,kind,tags,end in choices(u):
        if kind==end=="NOUN" and not tags:
            noun.append(k)
        if end=="ADJ":
            adj.append(k)
        if "CASE_GEN" in tags and end in ("NOUN","PROPN","PRON"):
            gen.append(k)
        if end in ("VERB","PRON","ADV","CONJ"):
            other.append(k)
    return dict(position=u["address"],raw=u["raw"],noun=noun,adj=adj,gen=gen,other=other)


def following_head(units,i,blocked,allow_gap):
    """Bir dış başa kadar en çok iki niteleyici. Birim, sınır veya eylem atlanmaz."""
    gap=[]
    for v in units[i+1:i+(4 if allow_gap else 2)]:
        if not good(v,blocked) or v["group"]!=units[i]["group"]:
            break
        if any(end=="VERB" and any(t.startswith("TAM_") for t in tags)
               for _,_,_,tags,end in choices(v)):
            break
        heads=[k for k in v["keys"] if describe(k) and unpack(k)[3]=="NOUN"]
        if heads:
            return link(v,heads),gap
        if (not allow_gap or any(nominal(k,"CASE_ACC") for k in v["keys"]) or
            not any(end in ("DET","ADJ") or (end=="ADV" and lower(root) in {"sadece","yalnızca"})
                    for _,root,_,_,end in choices(v))):
            break
        gap.append(v["address"])
    return None,[]


def inspect_pair(units,i,blocked):
    u=units[i]
    t=dict(position=u["address"],raw=u["raw"],kept=u["keys"],applied=False,
           left=None,head=[],cases=[],outer=None,gap=[],plain=[],pair=None,scope="kapsam_disi",
           refs=[],modes={m:[] for m in MODES},reason="kapsam_disi",branch=None)
    if not i or not good(u,blocked):
        return t
    v=units[i-1]
    if not good(v,blocked) or v["group"]!=u["group"]:
        return t
    types={k:describe(k) for k in sorted(set(u["keys"])) if describe(k)}
    if not types:
        return t
    left=modifiers(v)
    t.update(left=left,head=list(types),cases=sorted({x[1] for x in types.values()}),
             plain=sorted(k for k in set(u["keys"]) if nominal(k,"CASE_ACC")
                          and not any(z.startswith("POSS_") for z in unpack(k)[2])))
    if left["gen"]:
        t["scope"]="acik_ilgi"
        return t
    if not left["noun"]:
        t["scope"]="yalin_ad_yok"
        return t
    roots={x[0] for x in types.values()}
    nouns={lower(unpack(k)[0]) for k in left["noun"]}
    if len(nouns)!=1 or len(roots)!=1 or len(t["cases"])!=1:
        t["scope"]="taban_veya_hal_belirsiz"
        return t
    t["pair"]=[next(iter(nouns)),next(iter(roots))]
    case=t["cases"][0]
    if case in ("yalin","CASE_GEN"):
        t["outer"],t["gap"]=following_head(units,i,blocked,case=="CASE_GEN")
    if case=="yalin" and t["outer"]:
        t["scope"]="ust_bas"
    elif t["plain"]:
        t["scope"]="belirtme_rakibi"
    elif case=="CASE_GEN" and t["outer"]:
        t["scope"]="ic_ve_dis"
    elif case=="CASE_GEN":
        t["scope"]="ilgi_acik"
    elif any(unpack(k)[3] in ("ADJ","PRON") for k in types):
        t["scope"]="ki_oncesi"
    else:
        t["scope"]="yerel"
    return t


VALID={"yerel","ki_oncesi","ic_ve_dis"}


def sentence_id(units):
    return tuple(lower(v["raw"]) for v in units)


def build_index(sentences,excluded):
    """Kontrolleri dayanak yapma. Aynı metnin kopyaları tek tanıktır."""
    index=defaultdict(dict)
    for content,traces in sentences:
        for t in traces:
            if (t["scope"] not in VALID or t["position"] in excluded or
                    t["left"]["position"] in excluded or (t["outer"] and t["outer"]["position"] in excluded)):
                continue
            case=t["cases"][0]
            index[tuple(t["pair"])].setdefault((content,case),dict(
                position=t["position"],left=t["left"]["position"],case=case,
                all_possessed=set(t["head"])==set(t["kept"])))
    return index


def decide(rules,t,content,index):
    t["reason"]=t["scope"]
    if not t["pair"]:
        return t
    # Biçim aşaması yalnız koşullu K03.3 eşlemesidir.
    result=rules.review(t["position"],t["kept"],FLAGS,source="P458 koşullu baş karşılaştırması")
    require(not result["applied"] and [r["code"] for r in result["branches"]]==["K03.3"],"K03.3")
    paths=sorted(set(result["branches"][0]["compatible"]) & set(t["head"]))
    require(paths==t["head"],t["position"])
    t["modes"]["bicim"]=paths
    if t["scope"] not in VALID:
        return t
    t["modes"]["sinir"]=paths
    refs=[v for (text,case),v in index.get(tuple(t["pair"]),{}).items() if text!=content]
    t["refs"]=refs
    competing=t["left"]["adj"] or t["left"]["other"]
    if competing:
        t["reason"]="sol_tur_rakibi"
    elif not refs:
        t["reason"]="baska_baglam_yok"
    else:
        t["branch"]="K03.3"
        t["reason"]="yalin_ad_ve_tekrar"
        t["modes"]["ortak"]=paths
    # Yalnız duyarlılık ölçümü. Başın zorunlu iyeliği sol sözcüğü ad yapmaz.
    t["modes"]["tekrar"]=t["modes"]["ortak"]
    if (t["left"]["adj"] and any(r["all_possessed"] and r["case"] not in t["cases"] for r in refs)):
        t["modes"]["tekrar"]=paths
    return t
