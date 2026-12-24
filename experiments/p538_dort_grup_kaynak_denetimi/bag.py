"""P538. Karar için yalnız ham komşular, P21 yolları ve önceki kural kanıtları."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain, THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p533_kok_tur_ve_hal.bag import nominal_clause
from experiments.p536_dort_grup_aday_secimi.bag import pools, axis, PARTS, AXES as OLD_AXES
from experiments.p537_kok_siniri_ve_ek_fiil.bag import stem_matches, copula

BASE="ek37"
REFERENCES=(BASE,"dar37")
AXES=("eski38","incele38","ad38","iyelik38")
AXIS=dict(zip(OLD_AXES,AXES))
NEW=(*AXES,"dar38","ek38","genis38")
MODES=(*REFERENCES,*NEW)
ACC="CASE_ACC"
P3="POSS_3_SING"
P2="POSS_2_SING"
DAT="CASE_DAT"
INS="CASE_INS"
PL="NUMBER_PL"
LOC="CASE_LOC"
LINK={"ol","kal","bulun","var","yok","değil"}


def verbal(v):
    return v.pos=="VERB" and lower(v.lemma) not in LINK and "VOICE_PASS" not in v.tags


def related(v):
    return verbal(v) and (nominal_clause(v) or copula(v))


def environment(seq,i):
    left=list(window(seq,i,-1,2))
    right=list(window(seq,i,1,4))
    (lw,_),(_,prev)=(left+[("",[])]*2)[:2]
    (rw,vs),(_,after)=(right+[("",[])]*2)[:2]
    before,word=lower(lw),lower(rw)
    # İkinci bir sözcükteki fiil, ilk sözcüğün iyeliğini veya çatısını tamamlayamaz.
    governs=[]
    blockers=[]
    distance=0
    for n,(w,paths) in enumerate(right,1):
        if lower(w) in {"üzere","gibi","gereği","üzerine","kadar","göre","ile","olarak","için"}:
            break
        block=[v.key for v in paths if v.pos=="VERB" and
               ("VOICE_PASS" in v.tags or (lower(v.lemma) in LINK and v.tags))]
        if block:
            blockers=sorted(block)
            break
        governed=[v.key for v in paths if related(v)]
        if governed:
            governs=sorted(governed)
            distance=n
            break
        if any(v.finite() and "TAM_IMP" not in v.tags for v in paths):
            break
        if any(chain(v) and v.suffix("CASE_GEN") for v in paths):
            break
        # En çok bir yalın ad + yönelmeli öbek veya zarf / ulaç üzerinden geç.
        if not (any((v.bare(w) and v.pos=="ADV") or
                    (chain(v) and v.tags[-1:] in ((DAT,),("CASE_ABL",),(LOC,))) or
                    (verbal(v) and any(t.startswith("CONV_") for t in v.tags)) for v in paths)
                or (n==1 and any(v.pos=="NOUN" and v.bare(w) for v in paths))):
            break
    action=sorted(v.key for v in vs if verbal(v) and v.finite())
    nouns=[v for v in vs if chain(v)]
    far=sorted(v.key for v in after if chain(v) and THIRD.intersection(v.tags))
    # Başta isim-fiil ya da yalın ad, devamında iyelikli bir baş.
    nested=any((chain(v) and not v.tags) or (v.pos=="VERB" and v.end=="NOUN" and
               v.tags[-1:] in (("VN_MA",),("VN_IS",))) or v.end=="ADJ" for v in vs)
    prev_case=any(chain(v) and v.tags[-1:] in ((DAT,),(ACC,)) for v in prev)
    earlier=any(v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags for v in prev)
    return dict(left=before,right=word,governs=governs,distance=distance,blockers=blockers,
                action=action,linked_head=far if nested else [],
                plural=any(v.tags==(PL,) for v in nouns),
                owned=any(THIRD.intersection(v.tags) for v in nouns),
                predicate=any(v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags for v in vs),
                previous_case=prev_case,earlier=earlier,
                passive=any(v.pos=="VERB" and "VOICE_PASS" in v.tags for v in vs),
                infinitive=any(v.pos=="VERB" and v.end=="NOUN" and "INF_MAK" in v.tags
                               and "VOICE_PASS" not in v.tags for v in vs),
                boundary=not right,coord=i+1<len(seq) and lower(seq[i+1]["raw"]) in {"ve","veya"},
                nominal=any(chain(v) and not v.tags for v in vs))


def same_case(p,v):
    """İyelik-belirtme yarışında dış ekten önceki tüm yol birebir aynı olmalı."""
    return (p.lemma==v.lemma and p.pos==v.pos and p.end==v.end and
            p.tags[:-1]==v.tags[:-1] and p.suffix(P3) and v.suffix(ACC))


def back(p,v,f,c,base):
    if chain(v) and v.pos=="NOUN" and v.key==base.key:
        if p.end=="NOUN" and p.tags[1:]==v.tags and p.lemma!=v.lemma and not f["left_object"]:
            if p.pos=="ADJ" and p.tags[:1]==("A_NESS",) and f["base_forms"]>=2:
                if v.tags==(P3,) and f["clear_owner"] and not (f["clause"] or f["through"] or
                        f["modifier"] or f["attr_head"] or f["becoming"] or c["governs"]):
                    if c["boundary"] or c["right"]=="değil":
                        return 2,"Tamlayan ve öbek sonundaki iyelikli ad, dış çekim aynı"
                if f["det"] and not f["degree"] and not f["owner"]:
                    if v.tags==(DAT,) and c["infinitive"] and f["base_forms"]>=4:
                        return 3,"Yönelme ile yalın mastar ve bağımsız ad çekimi"
                    if v.tags in ((INS,),(P3,INS)):
                        return (2 if P3 in v.tags and c["action"] else 1,
                                "Belirleyicili ad ve değişmeyen araç hâli")
                if v.tags==(LOC,) and c["boundary"] and f["base_forms"]>=4:
                    return 1,"Öbek sonunda bulunma ekiyle çekimli ad"
            if p.pos=="VERB" and f["det"] and not (f["degree"] or f["owner"] or f["linker"]):
                if p.tags[:1]==("VN_MA",) and v.tags==(DAT,) and c["nominal"] and f["base_forms"]>=4:
                    return 1,"Eylem adıyla aynı yönelmede bağımsız ad"
                if p.tags[:1]==("VN_IS",) and v.tags==(INS,) and c["right"]=="değil":
                    return 2,"Araç hâli ve olumsuz ad yüklemi"
        if (p.finite() and p.pos=="VERB" and v.tags==(PL,) and f["det"] and c["earlier"]
                and f["end_of_sentence"] and f["base_forms"]>=3):
            return 3,"Önceki yüklem ve belirleyici ardından cümle sonunda çoğul ad"
        if (p.pos=="ADJ" and not p.tags and v.tags==(P3,) and f["clear_owner"]
                and f["becoming"] and f["finite"] and not f["modifier"]):
            return 1,"Tamlayan ve ol- ile iyelikli ad olasılığı"
    if (p.pos=="NOUN" and p.tags==(DAT,) and v.pos=="NOUN" and not v.tags
            and f["det"] and c["owned"] and not f["linker"] and not c["predicate"]):
        return 1,"İyelikli baş önünde eksiz ad"
    if (v.pos=="ADJ" and v.end=="NOUN" and v.tags==("ZERO_NOUN",PL) and
            p.tags==(PL,) and p.lemma==v.lemma and f["degree"] and c["boundary"]):
        return 1,"Derece belirteci ve adlaşmış sıfat"
    return 0,"Önceki seçim için ek kök veya çekim kanıtı yetersiz"


def object_link(p,v,f,c):
    if not same_case(p,v) or not f["owner"] or f["apostrophe"]:
        return 0,"Ortak kök ve iyelik-belirtme çifti doğrulanmadı"
    if (f["postpositional"] or f["linker"] or f["becoming"] or f["existential"] or
            c["right"] in {"üzerine","sonucu","gereği","hakkında","açısından"}):
        return 0,"Edat veya ad yüklemi nedeniyle iyelik korunuyor"
    if f["modifier"] and c["action"] and not c["passive"] and not c["owned"]:
        return 3,"Solda sıfat-fiil, sağda etken çekimli eylem"
    if c["governs"] and c["distance"]>=2 and not c["blockers"]:
        if any("VOICE_CAUS" in z.tags for z in parse(c["governs"])):
            return 2,"Aynı yolda ettirgen ve iyelikli fiilimsi"
        if c["distance"]>=3 and f["clear_owner"]:
            return 1,"Ara öbek ardından iyelikli fiilimsi"
    return 0,"Tamlayan ikinci bir nesne kanıtı sağlamıyor"


def modifier(p,v,f,c,raw):
    if not f["det"] or f["owner"] or f["left_linker"]:
        return 0,"Belirleyici yok veya solda kapsam belirsiz"
    if f["linker"] and c["right"] not in {"olarak","gibi","için"}:
        return 0,"Sağdaki edat hâli yönetebilir"
    if v.bare(raw) and v.pos=="ADJ" and not f["linker"]:
        if p.tags in ((P2,),("POSS_1_PLUR",)):
            if f["base_forms"]:
                return 0,"Ad kökünün çekim desteği var, kişi okuması korunuyor"
            if f["degree"] or c["coord"]:
                return 3,"Derece veya eş görevli niteleme ve tanıksız kişi kökü"
            if c["linked_head"] or f["head"] or c["owned"]:
                return 2,"Sağdaki ad ile kişi çekimine rakip sıfat"
        if p.tags==(DAT,) and (c["plural"] or (f["degree"] and c["boundary"])):
            return (2 if c["plural"] and not c["predicate"] else 1,"Çoğul baş veya dereceyle eksiz sıfat")
        if f["degree"] and p.tags==("CASE_EQU",):
            return 2,"Derece belirteciyle yalın niteleme"
        if p.tags==(P3,) and c["plural"] and not f["base_forms"]:
            return 2,"İyelik dayanağı yok ve çoğul baş var"
    if v.pos=="NOUN" and v.bare(raw) and p.tags in ((LOC,),(DAT,)) and not f["degree"]:
        if c["right"] in {"olarak","gibi"} and not f["left_gen"]:
            return 2,"Yalın ad isteyen edat veya benzetme"
        if f["full_forms"]>=2 and (c["passive"] or f["becoming"] or c["boundary"] or f["compound"]):
            return (2 if f["full_forms"]>=4 and c["passive"] else 1,"Eksiz adın çekim desteği ve öbek sınırı")
        if c["left"]=="bir" and f["end_of_sentence"] and not c["earlier"]:
            return 1,"Belirleyici ardından cümle sonundaki ad"
    if v.pos=="VERB" and v.finite():
        if v.tags==("TAM_IMP","AGR_2_PLUR") and c["left"]=="bir" and p.tags==(P2,) and not f["base_forms"]:
            return (3 if c["previous_case"] or c["boundary"] else 1,"Zayıf kişi adayı karşısında çoğul emir")
        if v.tags in (("TAM_OPT","AGR_1_PLUR"),("TAM_PAST","AGR_3_PLUR"),("TAM_PAST","AGR_1_SING")):
            if c["previous_case"] and c["boundary"] and (f["degree"] or c["left"]=="bir"):
                return 2,"Önceki nesne ve çekimli eylem"
    if v.pos=="ADV" and v.bare(raw) and p.tags in (("CASE_ABL",),(P2,)):
        if c["passive"] and not f["base_forms"] and not f["degree"]:
            return 1,"Edilgen yüklem önünde zarf okuması"
    if (v.pos=="VERB" and v.end=="NOUN" and v.tags==("VN_MA",) and p.tags==(DAT,)
            and c["right"]=="için"):
        return 2,"İçin öncesinde eksiz eylem adı"
    return 0,"Eksiz tür veya eylem için bağlam yetersiz"


def owned(p,v,f,c,raw):
    if f["left_linker"]:
        if v.bare(raw) and v.pos=="ADJ" and c["right"]=="bir" and c["linked_head"]:
            return 2,"Edat öbeği ardından belirleyicili niteleme"
        if v.bare(raw) and v.pos=="NOUN" and c["coord"] and p.suffix(P3):
            return 1,"Edat sonrası bağlı yalın ad"
        return 0,"Edat iyelik için tamlayan sayılmadı"
    if not f["owner"] or f["existential"] or f["becoming"]:
        return 0,"Tamlayan belirsiz veya ad yüklemi"
    if f["apostrophe"] and stem_matches(raw,v) and same_case(p,v):
        if c["governs"] and c["distance"]>=2:
            return 3,"Kesme öncesi tam kök ve sağda iyelikli fiilimsi"
        return 0,"Kesmeli adın nesne bağı doğrulanmadı"
    if f["apostrophe"]:
        return 0,"Kesmeli kökün çekim sınırı belirsiz"
    if f["clear_owner"] and p.suffix(P3) and v.pos=="NOUN" and v.tags==(P3,ACC):
        if chain(v) and lower(p.lemma) in {lower(v.lemma)+s for s in ("ın","in","un","ün")} and c["action"]:
            return 2,"İyelik ve belirtme aynı yolda, etken yüklem"
        if chain(v) and lower(p.lemma) in {lower(v.lemma)+s for s in ("n","ın","in","un","ün","sın","sin","sun","sün")} and not f["modifier"]:
            if c["right"] in {"de","da"} or c["infinitive"] or c["nominal"] or c["action"]:
                return 1,"Kısa kökte iyelik ve pronominal n ile belirtme"
    if v.bare(raw) and v.pos in {"ADJ","DET"} and p.suffix(P3) and f["clear_owner"]:
        if c["linked_head"] and not f["linker"] and not c["passive"]:
            return (2 if not c["owned"] and not c["predicate"] else 1,"İleride iyelikli baş, arada niteleyici")
        if c["coord"] and not f["base_forms"]:
            return 1,"Bağlı sıfat ve zayıf ad kökü"
        if c["owned"] and not c["predicate"] and not f["linker"] and f["base_forms"]<=2:
            return 1,"İkinci iyelikli ad niteleme olasılığını artırıyor"
    if (v.pos=="PRON" and v.end=="PRON" and v.tags==(ACC,) and lower(v.lemma) in {"ben","sen","biz","siz"}
            and p.suffix(P3) and c["governs"]):
        return 2,"Kişi zamiri ve iyelikli fiilimsi"
    if (v.pos=="ADJ" and v.end=="NOUN" and v.tags==("ZERO_NOUN",P3) and p.tags==(P3,)
            and f["clear_owner"] and c["infinitive"]):
        return 1,"Mastar önünde iyelikli adlaşmış sıfat"
    return 0,"İyelik, tür veya nesne ayrımı açık"


def select(previous,options,mode):
    if mode not in NEW:
        raise ValueError(mode)
    minimum={"dar38":3,"genis38":1}.get(mode,2)
    active=[z for z in options if z["level"]>=minimum and (mode not in AXES or z["axis"]==mode)]
    high=max((z["level"] for z in active),default=0)
    top=[z for z in active if z["level"]==high]
    if len(top)==1:
        return [top[0]["key"]],dict(level=high,tied=False,reason=top[0]["reason"])
    return previous,dict(level=high,tied=bool(top),reason="Eşit kanıt" if top else "P537 ortak korundu")


def decide(seq,row):
    old,review,allowed=pools(row)
    f=row["facts33"]["signals"]
    chosen=row[BASE]
    base,p=parse(row["ek32"]+chosen)
    i=row["i"]
    raw=seq[i]["raw"]
    c=environment(seq,i)
    prior=max(row["rule35"]["ek35"]["level"],row["rule36"]["dar36"]["level"],
              row["rule37"][BASE]["level"])
    opts=[]
    for v in parse(sorted(allowed-set(chosen))):
        kind=AXIS[axis(v.key,row["branch"],old,review)]
        if kind==AXES[0]:
            score,why=back(p,v,f,c,base)
        elif kind==AXES[1]:
            score,why=object_link(p,v,f,c)
        elif kind==AXES[2]:
            score,why=modifier(p,v,f,c,raw)
        else:
            score,why=owned(p,v,f,c,raw)
        # Mevcut olumlu kararın karşısındaki öneriyi yalnız geniş koşulda ölç.
        level=min(score,1) if prior else score
        opts.append(dict(key=v.key,axis=kind,level=level,proposed=score,reason=why))
    paths,rules={},{}
    for k in NEW:
        paths[k],rules[k]=select(chosen,opts,k)
    return dict(**paths,rule38=rules,facts38=dict(options=opts,context=c,prior=prior))
