"""Aynı izinli P21 yolunda kök, tür, dış çekim ve öbek denetimi."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain, THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p533_kok_tur_ve_hal.bag import nominal_clause

BASE="ek35"
REFERENCES=(BASE,"ek34")
AXES=("eski36","incele36","ad36","iyelik36")
NEW=(*AXES,"dar36","ek36")
MODES=(*REFERENCES,*NEW)
P3="POSS_3_SING"
ACC="CASE_ACC"
DAT="CASE_DAT"
PARTS=("önceki seçim","inceleme önerisi","K02.2 öneri dışı","K04.2 öneri dışı")
PART_BY_AXIS=dict(zip(AXES,PARTS))
PERSON={"ben","sen","biz","siz","o","bu","şu"}
NOMINAL={"VN_MA","VN_IS","A_NESS"}


def pools(row):
    old=set(row["ek32"])|{v["key"] for v in row["facts33"]["votes"]}
    review={v["key"] for v in row["facts35"]["options"] if v["source"]=="yol" and v["level"]==0}
    allowed=set(row["candidates"])
    if row["allowed"]:
        allowed.intersection_update(row["allowed"])
    return old,review,allowed


def axis(key,branch,old,review):
    if key in old:
        return "eski36"
    if key in review:
        return "incele36"
    return {"K02.2":"ad36","K04.2":"iyelik36"}[branch]


def neighborhood(seq,i):
    """En çok üç bitişik sözcük. Açık yüklem, aradaki nesne ve öbek sınırı geçilmez."""
    left=next(window(seq,i,-1,1),("",[]))[0]
    right=list(window(seq,i,1,3))
    (first,paths),(second,after)=(right+[("",[])]*2)[:2]
    # Birlikte bulunabilen ayrı ad ve sıfat okumaları.
    simple=any(chain(v) and not THIRD.intersection(v.tags) for v in paths)
    possessed=any(chain(v) and THIRD.intersection(v.tags) for v in paths)
    adj=any(v.pos=="ADJ" and v.bare(first) for v in paths)
    farther=any(chain(v) and THIRD.intersection(v.tags) for v in after)
    verb=clause=caused=part=False
    distance=0
    for j,(word,vs) in enumerate(right,1):
        active=[v for v in vs if v.pos=="VERB" and lower(v.lemma) not in {"ol","bulun","kal"}
                and "VOICE_PASS" not in v.tags]
        # İlgili kişi, çatı ve fiilimsi tek anahtarda kalır.
        governed=[v for v in active if nominal_clause(v)]
        finite=any(v.finite() for v in active)
        if governed or finite:
            clause=bool(governed)
            caused=any("VOICE_CAUS" in v.tags for v in governed)
            verb=finite
            part=any(any(t.startswith("PART_") for t in v.tags) for v in governed)
            distance=j
            break
        if any(v.finite() or v.suffix(ACC) or v.suffix("CASE_GEN") or
               (v.pos=="VERB" and ("VOICE_PASS" in v.tags or lower(v.lemma)=="ol")) for v in vs):
            break
        if not (any(v.bare(word) and v.pos in {"ADV","ADJ"} for v in vs) or
                lower(word) in {"da","de"} or any(chain(v) and v.suffix(DAT) for v in vs)):
            break
    return dict(left=lower(left),right=lower(first),simple=simple,possessed=possessed,
                adj=adj,farther=farther,verb=verb,clause=clause,caused=caused,part=part,distance=distance)


def evidence(kind,raw,base,current,v,f,c,root):
    """Düzey 0 inceleme, 1 geniş seçim, 2 dar seçim. None öneri yok."""
    det,owner=f["det"],f["owner"]
    strong=f["clear_owner"]
    head=f["head"] or f["attr_head"]
    support=f["base_forms"]
    exact=v.key==base.key
    nominal=chain(v) and v.pos=="NOUN"
    bare=v.bare(raw)
    third=current.suffix(P3)
    if kind=="eski36":
        # Eski seçime dönmek için türetimden bağımsız çekim kanıtı ara.
        if exact and nominal and current.tags[:1] and current.tags[0] in NOMINAL and current.tags[1:]==v.tags:
            aff=current.tags[0]
            stem=root.get("stem_forms",0)
            if aff=="A_NESS" and (det or strong) and not f["degree"] and not stem and support>=3:
                hard=support>=4 and (v.suffix("CASE_INS") or "NUMBER_PL" in v.tags or
                                     v.suffix("CASE_ABL") or v.suffix("POSS_1_SING"))
                return (2 if hard else 1,"Bağımsız ad çekimleri ve aynı dış zincir")
            if aff in {"VN_MA","VN_IS"} and det and not f["left_object"] and not owner:
                if stem>=3 and support>=5 and not f["degree"] and not f["linker"]:
                    return (2 if v.suffix("CASE_LOC") or v.suffix("CASE_ABL") else 1,
                            "Ad ve eylem kökünün ayrı çekim tanıkları")
            if aff=="VN_MA" and strong and v.suffix(P3) and not root.get("verb_forms",0) and support>=2:
                return 1,"Tamlanan ve tanıksız eylem kökü"
            return 0,"Türetim ve dış çekim yarışıyor"
        if nominal and v.suffix(P3) and current.suffix(ACC) and current.lemma==v.lemma:
            if strong and not (c["clause"] or f["through"] or f["modifier"]) and f["becoming"]:
                return 1,"Tamlayan ve ol- önünde iyelik"
            return 0,"İyelik ile nesne bağı belirsiz"
        if nominal and v.tags==("NUMBER_PL",) and det and current.finite() and support>=4:
            if not f["predicate"] and (f["head"] or f["existential"] or f["linker"]):
                return 1,"Belirleyici sonrasında çoğul ad"
        if bare and v.pos=="NOUN" and f["compound"] and det and f["full_forms"]>=2:
            return 1,"İyelikli baş önünde çekim tanıklı ad"
        return 0,"Önceki alternatif için yeni bağ yok"
    if kind=="incele36":
        if v.suffix(ACC) and third and owner and not (f["postpositional"] or f["becoming"]):
            if c["clause"] and c["caused"]:
                return 2,"Tamlayan ve ettirgen iyelikli fiilimsi"
            if f["modifier"] and c["verb"] and c["distance"]==1 and not strong:
                return 1,"Sıfat-fiilin nitelediği nesne ve etkin yüklem"
            if c["clause"] and c["distance"]>1 and not f["compound"] and not c["part"]:
                return 1,"Aradaki sözcükten sonra iyelikli eylem adı"
        if bare and nominal and f["compound"] and not owner and f["full_forms"]>=2:
            return 1,"Eksiz ad ve iyelikli baş"
        return 0,"İnceleme yoluna bağımsız nesne veya baş desteği yok"
    # Önceki önerilerin dışındaki tam kanonik yollar. K02 ve K04 aynı
    # sözcük türü kanıtını kullanır, tamlayanın kapsamını ayrı denetler.
    if v.pos=="PRON" and lower(v.lemma) in PERSON and v.tags==(ACC,) and v.end=="PRON":
        if (c["verb"] or c["clause"]) and not strong:
            return 2,"Zamir belirtmesi ve etkin eylem"
        if f["left_linker"] or (base.tags[:1]==("POSS_2_SING",) and not owner):
            return 1,"Edat sonrası veya kişi rakipli zamir"
        return 0,"Zamir için nesne bağı zayıf"
    if v.pos=="PROPN" and v.end=="PROPN" and v.suffix(ACC) and f["apostrophe"]:
        if c["clause"] and owner:
            return 2,"Kesmeli özel ad ve iyelikli fiilimsi"
        if (c["verb"] and not strong) or (owner and c["right"] in {"da","de"} and not f["existential"]):
            return 1,"Kesmeli adın eylem bağı"
        return 0,"Özel adda iyelik de mümkün"
    if bare and v.pos=="ADJ":
        if kind=="ad36" and det and head and not owner and not f["linker"]:
            if (base.suffix(DAT) or base.suffix("POSS_2_SING") or base.suffix("POSS_1_PLUR")) and not f["predicate"]:
                return (2 if c["simple"] and not c["possessed"] else 1,"Belirleyici ile ad arasında eksiz sıfat")
        if kind=="iyelik36" and third and not f["becoming"] and not f["existential"]:
            if owner and (c["farther"] and c["adj"] or (head and f["compound"] and support<=1)):
                return 2,"İyelikli baş sağda, arada sıfat"
            if (f["left_linker"] or owner) and head and support<=1 and not f["predicate"]:
                return 1,"Zayıf kök karşısında sağdaki ad"
        return 0,"Niteleme için sağ baş belirsiz"
    if bare and nominal:
        if kind=="ad36" and det and not owner:
            if base.suffix("CASE_ABL") and base.pos=="NOUN" and f["full_forms"]>=2 and not f["linker"]:
                return (2 if not f["head"] and not f["degree"] else 1,"Belirleyici ve eksiz adın çekim çeşitliliği")
            if base.suffix(DAT) and f["full_forms"]>=2 and f["compound"] and not f["degree"]:
                return 1,"İyelikli baştan önce eksiz ad"
        if kind=="iyelik36" and third and f["compound"] and f["left_linker"]:
            return 2,"Edat sınırı ve yeni belirtisiz tamlama"
        return 0,"Eksiz ad için çekim veya baş kanıtı sınırlı"
    if bare and v.pos=="ADV":
        if f["next_pronoun"] and f["det"] and not strong and base.suffix("CASE_INS"):
            return 1,"Zamirden önce eksiz zarf"
        return 0,"Zarf ve çekimli ad yarışıyor"
    if v.pos=="VERB" and v.end=="NOUN" and v.tags==("VN_MA",) and det and base.suffix(DAT):
        return (2 if f["compound"] and not owner else 0,"Eksiz eylem adı ve tamlama başı")
    if nominal and v.suffix(P3) and owner and (current.suffix(ACC) or current.pos=="ADJ"):
        if current.suffix(ACC) and strong and f["existential"] and not c["clause"]:
            return 2,"Açık tamlayan ve varlık yüklemi"
        return 0,"İyelik için ek bağ kanıtı gerekli"
    if nominal and v.suffix(ACC) and third and f["left_linker"]:
        if c["verb"] and not owner and c["distance"]==1 and not f["compound"]:
            return 1,"Edat sınırından sonra etkin yüklem"
        return 0,"Edat sonrasında nesne bağı zayıf"
    if v.pos=="ADJ" and v.end=="NOUN" and v.tags[:1]==("ZERO_NOUN",) and v.tags[1:]==base.tags:
        return 0,"Adlaşmış sıfatla doğrudan ad yarışıyor"
    if v.pos=="VERB" and v.finite() and base.suffix("NUMBER_PL"):
        return 0,"Çoğul ad veya geniş zaman"
    return None


def select(previous,options,mode):
    if mode not in NEW:
        raise ValueError(mode)
    active=[z for z in options if (mode not in AXES or z["axis"]==mode)
            and z["level"]>=(2 if mode=="dar36" else 1)]
    top=max((z["level"] for z in active),default=0)
    winners=[z for z in active if z["level"]==top]
    if len(winners)==1:
        return [winners[0]["key"]],dict(level=top,tied=False,reason=winners[0]["reason"])
    return previous,dict(level=top,tied=bool(winners),reason="Eşit kanıt" if winners else "P535 korundu")


def decide(seq,row):
    old,review,allowed=pools(row)
    i=row["i"]
    current=row[BASE]
    raw=seq[i]["raw"]
    base,chosen=parse(row["ek32"]+current)
    f=row["facts33"]["signals"]
    root=row.get("facts34",{}).get("root",{})
    ctx=neighborhood(seq,i)
    options=[]
    for v in parse(sorted(allowed-set(current))):
        kind=axis(v.key,row["branch"],old,review)
        result=evidence(kind,raw,base,chosen,v,f,ctx,root)
        if result is None:
            continue
        level,reason=result
        if level>0 and row["rule35"][BASE]["level"]>=level:
            level,reason=0,"P535 bağ kanıtı en az aynı düzeyde"
        options.append(dict(key=v.key,axis=kind,level=level,reason=reason))
    paths={}
    decisions={}
    for mode in NEW:
        paths[mode],decisions[mode]=select(current,options,mode)
    return dict(**paths,rule36=decisions,facts36=dict(options=options,context=ctx))
