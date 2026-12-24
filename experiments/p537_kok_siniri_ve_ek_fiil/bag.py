"""P537 karar katmanı. Yalnız komşular ve özgün aday yolları."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain
from experiments.p526_obek_ve_rakip_yol.bag import window

BASE="dar36"
BROAD="ek36"
REFERENCES=(BASE,BROAD)
AXES=("kok37","kesme37","diger37","bag37")
PARTS=("ad ve türetim","kesme ve iyelik","diğer kazanım","bağlam kontrolü")
NEW=(*AXES,"dar37","ek37","yorum37")
MODES=(*REFERENCES,*NEW)
P3="POSS_3_SING"
ACC="CASE_ACC"
DAT="CASE_DAT"
ABL="CASE_ABL"


def stem_matches(raw,v):
    """Açık kesme öncesini eksiksiz koru. Gizli kişi ekini kökten çıkarma."""
    pieces=raw.replace("’","'").split("'")
    return (len(pieces)==2 and all(pieces) and v.pos==v.end=="PROPN"
            and v.tags==(ACC,) and lower(pieces[0])==lower(v.lemma))


def copula(v):
    """Ettirgenlik, eylem adı, iyelik ve ek fiil aynı çözümleme içinde."""
    return (v.pos==v.end=="VERB" and v.tags[-4:] in (
            ("VN_MA",P3,"COP_GENERAL","AGR_3_SING"),("VN_IS",P3,"COP_GENERAL","AGR_3_SING"))
            and "VOICE_CAUS" in v.tags[:-4] and "VOICE_PASS" not in v.tags
            and not any(t.startswith(("TAM_","AGR_","CASE_","POSS_","COP_")) for t in v.tags[:-4]))


def surroundings(seq,i):
    right=list(window(seq,i,1,2))
    (word,paths),(next_word,following)=(right+[("",[])]*2)[:2]
    left=next(window(seq,i,-1,1),("",[]))[0]
    witnesses=sorted({v.key for v in paths if copula(v)})
    parallel=(lower(left) in {"benim","senin","onun","bizim","sizin","onların"}
              and lower(word)=="ile" and lower(next_word) in
              {"benim","senin","onun","bizim","sizin","onların"})
    return dict(left=lower(left),right=lower(word),after=lower(next_word),
                parallel=parallel,witnesses=witnesses,
                active=any(v.finite() and "VOICE_PASS" not in v.tags for v in paths))


def derive(prior,v,f):
    # Bir ad kökü lehine yeni kanıt aranırken dış çekim değişmemeli.
    if not (v.pos=="NOUN" and chain(v) and prior.pos=="ADJ" and prior.end=="NOUN"
            and prior.tags==("A_NESS",)+v.tags and v.lemma!=prior.lemma):
        return 0,"Türetim ve dış çekim aynı yolda doğrulanmadı"
    if f["degree"] or f["base_forms"]<3 or f["becoming"]:
        return 0,"Derece, yardımcı eylem veya yetersiz çekim desteği"
    if v.tags==(DAT,) and f["det"] and f["finite"] and not f["owner"]:
        return 2,"Belirleyici ile yüklem arasında yönelmeli ad"
    if v.tags==(P3,) and f["clear_owner"] and not (f["clause"] or f["through"]):
        if f["attr_head"]:
            return 0,"Sağdaki niteleyici ve başla iyelik kapsamı belirsiz"
        return (2 if f["finite"] or f["compound"] else 1,
                "Açık tamlayan, ad çekimi ve aynı üçüncü kişi iyeliği")
    return 0,"Araç hâli veya kişi eki tek başına kök sınırını değiştirmez"


def proper(raw,v,f,c,ctx):
    if not stem_matches(raw,v):
        return 0,"Kesme öncesi kök veya doğrudan belirtme korunmadı"
    if ctx["parallel"]:
        return 1,"Paralel tamlayanlar iyeliği destekliyor, geniş seçim karşılaştırması"
    if c["clause"] and f["owner"]:
        return 2,"Kesme sınırını koruyan nesne ve iyelikli fiilimsi"
    if c["verb"] and not f["clear_owner"]:
        return 2,"Tam özel ad ve etkin eylem"
    if f["owner"] and c["right"] in {"de","da"} and not f["existential"]:
        return 2,"Tam özel ad ve araya giren bağlaç"
    return 0,"Kesme sınırı tek başına belirtme kanıtı değil"


def other(prior,v,f):
    # P536 geniş önerisinin türünü ve ek dizisini tekrar sınar.
    if v.pos==v.end=="PRON" and v.tags==(ACC,) and (f["left_linker"] or
            (prior.tags[:1]==("POSS_2_SING",) and not f["clear_owner"])):
        return 2,"Zamir ve belirtme, edat sınırı veya ikinci kişi rakibi"
    if v.pos==v.end=="ADJ" and not v.tags and f["left_linker"] and f["head"] and not f["predicate"]:
        return 2,"Edat sonrası niteleme"
    if (prior.pos=="VERB" and prior.end=="NOUN" and prior.tags[:1] in (("VN_MA",),("VN_IS",))
            and v.pos=="NOUN" and chain(v) and prior.tags[1:]==v.tags):
        if f["det"] and f["base_forms"]>=5 and not (f["left_object"] or f["owner"]):
            return 2,"Belirleyici ve eylem adıyla aynı çekimde ad"
        if f["clear_owner"] and v.tags==(P3,) and f["base_forms"]>=2:
            return 2,"Açık tamlayan ve iyelikli ad"
    return 0,"Önceki geniş karar için ek tür desteği yok"


def contextual(prior,v,f,ctx):
    if (ctx["witnesses"] and f["clear_owner"] and not (f["becoming"] or f["postpositional"])
            and prior.pos==prior.end==v.pos==v.end=="NOUN" and v.lemma==prior.lemma
            and prior.suffix(P3) and v.suffix(ACC) and prior.tags[:-1]==v.tags[:-1]):
        return 2,"Tamlayan ile ek fiilli ettirgen eylem adı arasında nesne"
    if (prior.pos==prior.end=="NOUN" and not prior.tags and v.pos==v.end=="NOUN"
            and v.tags==(ABL,) and f["det"] and ctx["active"] and not f["owner"]):
        return 0,"Eksiz ad ve ayrılma hâli yarışıyor, yalnız kaynak incelemesi"
    return None


def select(previous,options,mode):
    if mode not in NEW:
        raise ValueError(mode)
    # Yorum, yalnız inceleme için ayrılma yolu ile paralel iyeliği karşılaştırır.
    pool=[v for v in options if (mode not in AXES or mode==v["axis"]) and
          (v["level"]>=(2 if mode in ("dar37","yorum37") else 1)
           or (mode=="yorum37" and v["shadow"]))]
    best=max((v["level"] for v in pool),default=0)
    top=[v for v in pool if v["level"]==best]
    if len(top)==1:
        return [top[0]["key"]],dict(level=best,tied=False,reason=top[0]["reason"])
    return previous,dict(level=best,tied=len(top)>1,reason="Eşit kanıt" if top else "P536 dar korundu")


def decide(seq,row):
    i=row["i"]
    raw=seq[i]["raw"]
    f=row["facts33"]["signals"]
    c=row["facts36"]["context"]
    ctx=surroundings(seq,i)
    chosen=row[BASE]
    prior=parse(chosen)[0]
    allowed=set(row["candidates"])
    if row["allowed"]:
        allowed.intersection_update(row["allowed"])
    active={z["key"] for z in row["facts36"]["options"] if z["level"]>0}
    tied=row["rule36"][BROAD]["tied"]
    options=[]
    for v in parse(sorted(allowed-set(chosen))):
        candidate=contextual(prior,v,f,ctx)
        if candidate is not None:
            axis="bag37"
            level,reason=candidate
        elif v.key in active and v.pos=="PROPN" and f["apostrophe"] and (row[BROAD]==[v.key] or tied):
            axis="kesme37"
            level,reason=proper(raw,v,f,c,ctx)
        elif v.key in active and row[BROAD]==[v.key]:
            if prior.tags[:1]==("A_NESS",):
                axis="kok37"
                level,reason=derive(prior,v,f)
            else:
                axis="diger37"
                level,reason=other(prior,v,f)
        else:
            continue
        options.append(dict(key=v.key,axis=axis,level=level,reason=reason,
                            shadow=axis=="bag37" and level==0 and v.tags==(ABL,)))
    paths={}
    rules={}
    for mode in NEW:
        paths[mode],rules[mode]=select(chosen,options,mode)
    return dict(**paths,rule37=rules,facts37=dict(options=options,context=ctx))
