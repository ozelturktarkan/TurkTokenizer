"""Ham birimler ve donmuş adaylarla ayrılma, zaman ve koşul ilişkileri."""
from experiments.p453_arac_adi.bag import unpack, lower
from experiments.p468_zaman_eylem_zinciri.bag import paths, regular

FLAGS = {
    "K13.1": ["eylem_zaman_dayanagi","once_kapsami_dogrulandi"],
    "K13.2": ["ayrilma_isteyen_yuklem","eylem_adi_kaynak"],
    "K13.3": ["eylem_bagi","is_atlaniyor","madan_bicimi"],
    "K13.4": ["kosul_bagi","gerekli_is_yok","madan_bicimi"],
    "K13.5": ["kacinilmazlik_kalibi","madan_bicimi"],
}
BREAK = {"ama","fakat","oysa","çünkü","ancak","lakin"}
ADVERSE = {"olanaksız","imkânsız","imkansız"}
GOVERN = {"kaynaklan","kaynakla","doğ","türe","vazgeç","kaçın","çekin","sakın"}


def with_tag(unit,tag):
    return any(tag in unpack(k)[2] for k in paths(unit))


def predicate_keys(unit):
    # Ad yüklemli rakipler ve yalın ikinci tekil emir her ada fiil değeri vermesin.
    out = []
    for key in paths(unit):
        _,_,tags,end = unpack(key)
        if end!="VERB" or not any(t.startswith("AGR_") for t in tags):
            continue
        if any(t.startswith(("VN_","PART_","CONV_","INF_")) for t in tags):
            continue
        if not any(t.startswith("TAM_") for t in tags):
            continue
        if "TAM_IMP" in tags and "AGR_2_PLUR" not in tags:
            continue
        if "TAM_OPT" in tags and len(paths(unit))>1:
            continue
        out.append(key)
    return out


def strength(unit,keys):
    if not keys:
        return 0
    tags = {t for k in keys for t in unpack(k)[2]}
    if any(
            {"ABILITY","POLARITY_NEG"}<=set(unpack(k)[2]) for k in keys):
        return 5
    if len(paths(unit))==len(keys) or tags & {"TAM_PROG1","TAM_PROG2","TAM_PAST","COP_PAST","ABILITY"}:
        return 4
    if "TAM_IMP" in tags or any(t.startswith("AGR_") and t!="AGR_3_SING" for t in tags):
        return 3
    return 2 if "TAM_AOR" in tags or "TAM_EVID" in tags else 1


def window(seq,i,start,limit=24):
    # Virgül ve aktarma sınırlarını geçerken ikinci cümleye bağ kurma.
    commas,quote = 0,None
    for j in range(start,min(len(seq),i+limit+1)):
        u = seq[j]
        s = lower(u["raw"])
        if u["group"]!=seq[i]["group"]:
            return
        if s in ("'","‘","’"):
            quote = None if quote else s
            continue
        if quote:
            continue
        if s=="," and commas<1:
            commas += 1
            continue
        if s=="-" and j==i+1 and any(x["raw"]=="-" for x in seq[max(0,i-6):i]):
            continue
        if s in BREAK or (not u["word"] and not s.isdigit()):
            return
        yield j


def event(seq,indices,temporal=False):
    best = (0,None,[])
    for j in indices:
        unit = seq[j]
        keys = predicate_keys(unit)
        score = strength(unit,keys)
        if not score:
            continue
        # Örneğin sıfat-fiil + ad, tek başına ana yargı sayılmaz.
        if score<=2 and any(t.startswith("PART_") for k in paths(unit) for t in unpack(k)[2]) and (
                regular(seq,j,j+1) and any(unpack(k)[3]=="NOUN" for k in paths(seq[j+1]))):
            continue
        if score>best[0]:
            best = score,j,keys
        if score>=3 or (not temporal and score==2 and j+1<len(seq) and seq[j+1]["raw"] in (".",",","!","?")):
            break
    return best[1:]


def source_keys(seq,i):
    if not regular(seq,i,i+1):
        return []
    j = i+1
    coordinated = (regular(seq,i,i-2) and regular(seq,i,i-1) and
                   lower(seq[i-1]["raw"]) in {"ve","veya","ile"} and with_tag(seq[i-2],"VN_MA"))
    result = []
    for k in paths(seq[j]):
        root,_,tags,end = unpack(k)
        verbal = (k in predicate_keys(seq[j]) or any(t.startswith(("PART_","INF_","VN_")) for t in tags))
        if not verbal:
            continue
        if root=="gel" and "PART_FUT" in tags and regular(seq,i,j+1) and any(
                unpack(y)[3]=="NOUN" and "CASE_DAT" in unpack(y)[2] for y in paths(seq[j+1])):
            result.append(k)
        if root in GOVERN and (coordinated or root in {"kaynaklan","kaynakla","türe"}):
            result.append(k)
    return result


def inspect(seq,i,rules):
    u = seq[i]
    keys = paths(u)
    out = dict(position=u["address"],raw=u["raw"],kept=u["keys"],applied=False,branch=None,
               anchor=None,anchor_keys=[],supported=[],event=None,event_keys=[],reason="dayanak yetersiz",
               frame=None,signals=[])
    if not keys or u["address"] in rules.controls or not lower(u["raw"]).endswith(("madan","meden")):
        return out
    nom = [k for k in keys if unpack(k)[2][-2:]==("VN_MA","CASE_ABL") and unpack(k)[3]=="NOUN"]
    adv = [k for k in keys if unpack(k)[2][-1:]==("CONV_MADAN",) and unpack(k)[3]=="ADV"]
    if not (adv or nom) or i+1==len(seq):
        return out
    if not regular(seq,i,i+1):
        if seq[i+1]["raw"] not in (",","-") or seq[i+1]["group"]!=u["group"]:
            return out
        if i+2<len(seq) and lower(seq[i+2]["raw"])=="önce":
            return dict(out,reason="önce kapsamı kesildi")
    return decide(seq,i,rules,out,nom,adv)


def impossible(key):
    root,_,tags,end = unpack(key)
    negative = root in ADVERSE or (root in {"olanak","imkân","imkan"} and "WITHOUT" in tags)
    return negative and end=="VERB" and any(t.startswith("COP_") for t in tags)


def decide(seq,i,rules,out,nom,adv):
    def link(code,j,anchors,e,events,why,frame=None):
        choices = nom if code in ("K13.1","K13.2") else adv
        gate = rules.review(out["position"],out["kept"],FLAGS[code],source="P469 · bağlam")
        if gate["applied"] or [x["code"] for x in gate["branches"]]!=[code]:
            raise ValueError(code)
        return dict(out,branch=code,anchor=seq[j]["address"],anchor_keys=anchors,
                    event=seq[e]["address"],event_keys=events,reason=why,frame=frame,
                    supported=sorted(set(gate["compatible"])&set(choices)),signals=FLAGS[code])

    j = i+1
    right = seq[j]
    s = lower(right["raw"])
    if s=="önce":
        anchors = [k for k in paths(right) if unpack(k)[0]=="önce" and unpack(k)[3] in ("ADV","POSTP","ADP")]
        span = list(window(seq,i,j+1))
        paired = (span[:2]==[j+1,j+2] and lower(seq[j+1]["raw"]) in ("veya","ya","ve") and
                  lower(seq[j+2]["raw"])=="sonra" and paths(seq[j+2]))
        if not anchors or not span:
            return dict(out,reason="önce dayanağı eksik")
        if lower(seq[span[0]]["raw"]) in ("veya","ya","ve") and not paired:
            return dict(out,reason="sıralama belirsiz")
        e,ev = event(seq,span[2:] if paired else span,True)
        if e is None or any(lower(seq[z]["raw"])=="sonra" for z in span if z<e and
                            z>j+1 and seq[z-1]["raw"]==","):
            return dict(out,reason="önce kapsamı belirsiz")
        return link("K13.1",j,anchors,e,ev,"önce ve bağlı eylem",
                    seq[j+2]["address"] if paired else None)
    if s in ("sonra","evvel","beri","itibaren"):
        return dict(out,reason="başka zaman ilgeci")
    src = source_keys(seq,i) if nom else []
    if src:
        return link("K13.2",j,src,j,src,"ayrılma isteyen eylem veya kaynak bildiren ortaç")
    if not adv:
        return dict(out,reason="bağımsız zarf-fiil adayı yok")
    finite = predicate_keys(right)
    idiom = [k for k in finite if unpack(k)[0]=="et" and {"ABILITY","POLARITY_NEG"}<=set(unpack(k)[2])]
    if idiom:
        return link("K13.5",j,idiom,j,idiom,"edememe kalıbı")
    stop = [k for k in paths(right) if unpack(k)[0]=="dur" and {"ABILITY","INF_MAK"}<=set(unpack(k)[2])]
    if stop:
        for z in window(seq,i,j+1,4):
            if any(impossible(k) for k in paths(seq[z])):
                return link("K13.5",j,stop,j,stop,"durabilme ve olanaksızlık",seq[z]["address"])
            if lower(seq[z]["raw"]) not in ("de","da"):
                break
        return dict(out,reason="kalıp eksik")
    span = list(window(seq,i,j))
    e,ev = event(seq,span)
    if e is None or any(lower(seq[z]["raw"]) in {"önce","evvel","sonra"} for z in span if z<e):
        return dict(out,reason="eylem veya zaman kapsamı belirsiz")
    inability = [k for k in ev if {"ABILITY","POLARITY_NEG"}<=set(unpack(k)[2])]
    if inability and e-i<=6 and not any(seq[z]["raw"]=="," for z in range(j,e)):
        return link("K13.4",e,inability,e,inability,"olumsuz yeterlik ve gerekli iş")
    if any("POLARITY_NEG" in unpack(k)[2] or "TAM_IMP" in unpack(k)[2] for k in ev):
        return dict(out,reason="olumsuzluk veya emir kapsamı belirsiz")
    if e-i>12 or any(lower(seq[z]["raw"]) in ("çoktan","henüz","vakit") for z in span if z<e):
        return dict(out,reason="örtük zaman sınırı olası")
    return link("K13.3",e,ev,e,ev,"olumlu eylemle yapılmayan iş varsayımı")
