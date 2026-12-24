"""K18.2 · Ham birimler ve fiziksel adaylar üzerinde ortak eylem ara."""
from experiments.p458_belirtisiz_tamlama.bag import lower, choices, good, unpack
from .hazirla import require

CONJ={"ve","veya","yahut"}
ACC="CASE_ACC"
ABL="CASE_ABL"
DAT="CASE_DAT"
FLAGS=("esgudum_siniri","ortak_bas_kaniti")
# Bu listedeki eylemler ilgili hâli alabilir. Liste veri etiketleriyle genişletilmez.
FRAMES={ACC:{"aç","kapat","görüntüle","incele","sil","seç","ekle","taşı","oku",
             "kaydet","göster","yükle","kullan","düzenle","karşılaştır","değiştir"},
        ABL:{"ekle","taşı","al","seç","aktar","çıkar","kaldır","kopyala","yükle","indir"}}
ROLE={ACC:"belirtili_nesne",ABL:"kaynak"}
MODES=("hal","bitisik","ortak")
THIRD={"POSS_3_SING","POSS_3_PLUR"}


def noun(u,case):
    # Bir yoldaki dış hâli başka bir yoldaki iyelikle birleştirme.
    keys=[]
    for key,_,kind,ts,end in choices(u):
        if kind not in ("NOUN","PROPN") or end not in ("NOUN","PROPN") or ts[-1:]!=(case,):
            continue
        body=ts[:-1]
        if body[:1]==("NUMBER_PL",):
            body=body[1:]
        if not body or (len(body)==1 and body[0].startswith("POSS_")):
            keys.append(key)
    return keys


def bare(u):
    return any(kind==end=="NOUN" and not ts for _,_,kind,ts,end in choices(u))


def is_conj(u):
    return lower(u["raw"]) in CONJ and any(end=="CONJ" for *_,end in choices(u))


def finite(u):
    return [key for key,_,_,ts,end in choices(u)
            if end=="VERB" and any(v.startswith("TAM_") for v in ts)]


def subordinate(u):
    return any(end=="ADV" and any(t.startswith("CONV_") for t in ts)
               for _,_,_,ts,end in choices(u))


def suitable(u,case):
    valid=[]
    for key in finite(u):
        root,kind,ts,_=unpack(key)
        if kind=="VERB" and lower(root) in FRAMES[case] and "VOICE_PASS" not in ts:
            valid.append(key)
    return valid


def prefix(u):
    return bare(u) or any(end in ("ADJ","DET") for *_,end in choices(u))


def bridge(u):
    # Örn. bir ad, araç adı ve yönelmeli hedef. Türemiş adlara izin ver.
    return any(end in ("NOUN","PROPN","ADJ","DET") and not any(t.startswith("CASE_") for t in ts)
               for _,_,_,ts,end in choices(u))


def action(at,start,case):
    gap=[]
    for j in range(start,start+4):
        v=at(j)
        if not v or is_conj(v):
            return None,"eylem_siniri"
        if finite(v):
            keys=suitable(v,case)
            if not keys:
                return None,"eylem_uyumsuz"
            if gap and (case!=ABL or not noun(gap[-1],DAT)):
                return None,"yonelme_yok"
            return dict(position=v["address"],keys=keys,gap=[x["address"] for x in gap]),"ortak_eylem"
        if case!=ABL or subordinate(v) or noun(v,ACC) or noun(v,ABL):
            return None,"ara_oge"
        if gap and noun(gap[-1],DAT):
            return None,"yonelme_sonrasi"
        if not bridge(v) and not noun(v,DAT):
            return None,"ara_oge"
        gap.append(v)
    return None,"uzak_eylem"


def inspect(units,i,blocked,rules):
    u=units[i]
    if lower(u["raw"]) not in CONJ:
        return None
    q=dict(position=u["address"],left=None,right=None,prefix=[],shared_cases=[],case=None,
           role=None,action=None,left_keys=[],right_keys=[],signals=[],branch=None,
           modes={m:False for m in MODES},echo=[],reason=None,applied=False)
    def stop(reason):
        q["reason"]=reason
        return q
    def at(j):
        if 0<=j<len(units):
            v=units[j]
            if v["group"]==u["group"] and good(v,blocked):
                return v
        return None
    if not at(i) or not is_conj(u):
        return stop("baglac_yok")
    a=at(i-1)
    if not a:
        return stop("sol_sinir")
    q["left"]=a["address"]
    if finite(a) or subordinate(a):
        return stop("ayri_eylem")
    left={case:noun(a,case) for case in (ACC,ABL)}
    if not any(left.values()):
        return stop("sol_hal_yok")
    mods=[]
    for j in range(i+1,i+4):
        b=at(j)
        if not b or is_conj(b) or finite(b) or subordinate(b):
            return stop("sag_sinir")
        right={case:noun(b,case) for case in (ACC,ABL)}
        if any(right.values()):
            break
        if not prefix(b):
            return stop("sag_oge")
        mods.append(b)
    else:
        return stop("bas_yok")
    q["right"]=b["address"]
    q["prefix"]=[m["address"] for m in mods]
    common=[case for case in (ACC,ABL) if left[case] and right[case]]
    q["shared_cases"]=common
    if len(common)!=1:
        return stop("hal_belirsiz" if common else "hal_farki")
    case=common[0]
    q.update(case=case,left_keys=left[case],right_keys=right[case])
    q["modes"]["hal"]=True
    q["signals"]=[FLAGS[0]]
    act,reason=action(at,j+1,case)
    if not act:
        return stop(reason)
    q["action"]=act
    q["role"]=ROLE[case]
    q["signals"]=list(FLAGS)
    result=rules.review(q["position"],u["keys"],FLAGS,source="P461 · bağlaç ve ortak eylem")
    require(not result["applied"] and result["reasons"]==["relation_only"]
            and [x["code"] for x in result["branches"]]==["K18.2"]
            and result["branches"][0]["relation_only"] and not result["branches"][0]["compatible"],
            "K18.2 ilişki sözleşmesi")
    q["branch"]=result["branches"][0]["code"]
    q["modes"].update(bitisik=not act["gap"],ortak=True)
    return stop(reason)


def parallel(q,t):
    """İki ayrı komutta aynı ad gövdeleri aynı sırayla ve başka hâlde mi?"""
    if q["case"]!=ACC or t["case"]!=ABL or not q["branch"] or not t["branch"]:
        return []
    def matching(field,require_plural):
        other={(lower(r),kind,ts[:-1]) for r,kind,ts,_ in map(unpack,t[field])}
        out=[]
        for k in q[field]:
            r,kind,ts,_=unpack(k)
            body=ts[:-1]
            if require_plural and body!=("NUMBER_PL",):
                continue
            if not require_plural and (not body or body[-1] not in THIRD):
                continue
            if (lower(r),kind,body) in other:
                out.append(k)
        return out
    left=matching("left_keys",True)
    right=matching("right_keys",False)
    return left if right else []


def sentence(units,blocked,rules):
    result={}
    indices={u["address"]:i for i,u in enumerate(units)}
    for i,u in enumerate(units):
        q=inspect(units,i,blocked,rules)
        if q:
            result[q["position"]]=q
    # İki komutun sınırını yalnız aradaki ve ile doğrula. Bu ek kanıt dalı açamaz.
    for q in result.values():
        if not q["branch"] or q["case"]!=ACC:
            continue
        start=indices[q["action"]["position"]]
        for t in result.values():
            if not t["branch"] or t["case"]!=ABL:
                continue
            end=indices[t["left"]]
            if not 2<=end-start<=4:
                continue
            join=units[start+1]
            if not all(good(x,blocked) and x["group"]==join["group"] for x in units[start:end+1]):
                continue
            if not is_conj(join) or lower(join["raw"])!="ve":
                continue
            if any(finite(x) or subordinate(x) or is_conj(x) for x in units[start+2:end]):
                continue
            keys=parallel(q,t)
            if keys:
                q["echo"].append(dict(conjunction=t["position"],keys=keys))
    return result
