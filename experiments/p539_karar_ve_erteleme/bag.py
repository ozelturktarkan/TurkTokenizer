"""Yalnız P538'in rakip kararları, P21 yolları ve bitişik sözcükler."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain, THIRD
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p538_dort_grup_kaynak_denetimi.bag import verbal, same_case, P3, P2, ACC, DAT, INS, PL, LOC

BASE="ek38"
WIDE="genis38"
OLD="ek37"
REFERENCES=(BASE,WIDE,OLD)
PARTS=("ortak kazanım","ortak kayıp","geniş ek kazanım","geniş ek kayıp")
AXES=("kok39","nesne39","tur39","bas39")
NEW=(*AXES,"dar39","ek39","genis39","ihtiyat39")
MODES=(*REFERENCES,*NEW)
HISTORY=("E","dar26","ek28","ek32",OLD,BASE,WIDE)
GEN="CASE_GEN"


def environment(seq,i):
    left=list(window(seq,i,-1,2))
    right=list(window(seq,i,1,5))
    (_,before),(_,far)=(left+[("",[])]*2)[:2]
    (rw,first),(_,second)=(right+[("",[])]*2)[:2]
    def proof(paths,test):
        return sorted({v.key for v in paths if test(v)})
    # -DIK/-AcAK + kişi ve -DIK/-AcAK + ilgi ayrı tam yollardır.
    future=proof(before,lambda v:v.pos=="VERB" and v.end=="ADJ" and
                 v.tags[-2:]==("PART_FUT",P2))
    left_gen=proof(before,lambda v:v.end in {"NOUN","ADJ","PRON","PROPN"} and v.suffix(GEN))
    pred=proof(first,lambda v:verbal(v) and v.finite() and "TAM_IMP" not in v.tags)
    action_roots={v.lemma for v in parse(pred)}
    part=proof(first,lambda v:verbal(v) and v.lemma in action_roots and
               v.end in {"ADJ","NOUN"} and "PART_FUT" in v.tags)
    function=proof(first,lambda v:v.pos in {"CONJ","ADP"} and v.bare(rw))
    imperative=proof(first,lambda v:verbal(v) and v.finite() and "TAM_IMP" in v.tags)
    # Bir bağlacı sırf emir adayı var diye çekimli eylem sayma.
    action=pred or ([] if function else imperative)
    following=[]
    if lower(rw) in {"da","de"} and function:
        for distance,(_,paths) in enumerate(right[1:],2):
            if any(v.pos=="VERB" and "VOICE_PASS" in v.tags for v in paths):
                break
            act=proof(paths,lambda v:verbal(v) and (
                (v.finite() and "TAM_IMP" not in v.tags) or v.tags[-2:]==("PART_DIK","CASE_ABL")
                or any(t.startswith("CONV_") for t in v.tags)))
            if act:
                following=[distance,act]
                break
            if any(v.finite() and "TAM_IMP" not in v.tags for v in paths):
                break
            if not any(v.end in {"NOUN","ADJ","DET","ADV","PROPN"} for v in paths):
                break
    return dict(left_future=future,left_gen=left_gen,predicate=pred,right_part=part,
                function=function,imperative=imperative,action=action,following=following,
                prior_dat=proof(far,lambda v:v.pos==v.end=="PRON" and v.suffix(DAT)),
                prior_acc=proof(far,lambda v:v.pos==v.end=="PRON" and v.suffix(ACC)),
                prior_degree=any(v.pos=="ADV" and not v.tags for v in far),
                passive_part=proof(first,lambda v:v.pos=="VERB" and "VOICE_PASS" in v.tags
                                   and any(t.startswith("PART_") for t in v.tags)),
                head_dat=proof(first,lambda v:chain(v) and v.tags[-2:]==(P3,DAT)),
                nested_dat=proof(second,lambda v:chain(v) and v.tags[-2:]==(P3,DAT)),
                first_adj=any(v.end=="ADJ" and v.bare(rw) for v in first),
                second_loc=any(chain(v) and v.suffix(LOC) for v in second))


def strong_change(p,v,f,c,root):
    """P538 ortak kararının ikincil kanıtı. p önceki, v ortak seçim."""
    if (p.pos=="ADJ" and p.end=="NOUN" and chain(v) and v.pos=="NOUN" and
            v.tags==(P3,INS) and p.tags==("A_NESS",P3,INS) and f["det"]):
        if (c["prior_dat"] and not c["prior_acc"] and c["predicate"] and
                root.get("stem_forms",0)>=2 and not root.get("verb_forms",0)):
            return "kok39",2,"Yönelmeli zamir ve bağımsız sıfat köküyle türetimi koru",False
        return "kok39",0,"Aynı iyelik ve araç hâlinde türetime dönüş için destek yok",False
    if same_case(p,v) and f["modifier"]:
        if c["left_future"] and c["left_gen"] and c["right_part"] and c["predicate"]:
            return "nesne39",0,"İki yanda gelecek okuması var, nesne bağı ve iyelik ayrıca karşılaştırılır",True
        return "nesne39",0,"Niteleyen fiilimsi ve etken eylemle nesne okumasını koru",False
    if v.tags==(P3,ACC) and p.suffix(P3) and c["function"] and c["imperative"]:
        if f["clear_owner"] and c["following"]:
            return "nesne39",0,"Bağlaçtan sonraki eylem ile iyelikli nesneyi doğrula",False
        return "nesne39",1,"Bağlacın emir okuması tek başına yetersiz",False
    return "bas39",0,"Ortak seçimle çelişen bağımsız kanıt yok",False


def weak_change(p,v,f,c,old,root,raw):
    """Yalnız geniş koşulun önerisini ikinci bir yapı ile karşılaştır."""
    if p.pos=="ADJ" and p.end=="NOUN" and chain(v) and p.tags==("A_NESS",)+v.tags:
        if v.tags==(INS,) and c["passive_part"] and f["det"] and not f["owner"]:
            return "kok39",3,"Edilgen sıfat-fiilden önce araç hâlli ad"
        if v.tags==(LOC,) and f["degree"] and f["end_of_sentence"] and f["base_forms"]>=3:
            return "kok39",2,"Derece ve cümle sonunda bulunma hâlli ad"
        return "kok39",0,"Araç hâli tek başına türetimi kaldırmaz"
    if (p.pos=="VERB" and p.end=="NOUN" and p.tags==("VN_MA",DAT) and chain(v) and v.tags==(DAT,)):
        if f["det"] and old["nominal"] and not root.get("stem_forms",0) and f["base_forms"]>=4:
            return "kok39",1,"Yönelmede ad ve eylem adı için benzer çekim desteği"
        return "kok39",0,"Eylem kökünün bağımsız çekimleri var"
    if same_case(p,v):
        if f["clear_owner"] and old["governs"] and old["distance"]>=3 and not old["blockers"]:
            if c["nested_dat"] and not c["first_adj"]:
                return "nesne39",3,"Arada iyelikli yönelme öbeği ve sağda iyelikli fiilimsi"
            if c["first_adj"] and c["second_loc"]:
                return "nesne39",1,"Arada bulunma öbeği, nesne bağı olası"
        return "nesne39",0,"Öbek içindeki nesne bağı açık değil"
    if v.pos=="ADJ" and v.end=="NOUN" and p.lemma==v.lemma and v.tags==("ZERO_NOUN",)+p.tags:
        if p.tags==(PL,) and f["degree"] and old["boundary"] and not c["prior_degree"]:
            return "tur39",2,"Öbek sonunda derece ile adlaşmış sıfat"
        if p.tags==(P3,) and f["clear_owner"] and old["infinitive"]:
            return "tur39",2,"Açık tamlayan, adlaşmış sıfat ve mastar"
    if p.pos=="ADJ" and not p.tags and chain(v) and v.tags==(P3,) and f["clear_owner"]:
        if f["becoming"] and old["predicate"] and not f["modifier"]:
            return "bas39",2,"Açık tamlayan ve ol- yükleminden önce iyelikli ad"
    if v.bare(raw):
        if v.pos=="NOUN" and p.tags==(DAT,) and old["owned"]:
            if c["head_dat"] and f["det"] and not (f["owner"] or f["left_gen"] or f["clause"]):
                return "bas39",2,"Yönelmeyi iyelikli baş taşıyor"
            return "bas39",0,"Başın çekimi önceki yönelmeyi dışlamıyor"
        if v.pos=="NOUN" and p.tags in ((DAT,),(LOC,)) and f["det"] and not f["linker"]:
            if f["full_forms"]>=2 and old["boundary"]:
                return "tur39",3 if f["end_of_sentence"] else 2,"Bağımsız çekimli ad ve öbek sınırı"
            if f["full_forms"]>=3 and f["becoming"] and old["predicate"]:
                return "tur39",2,"Ol- yükleminden önce eksiz ad"
        if v.pos=="ADJ" and p.tags==(DAT,) and f["degree"] and old["boundary"] and not f["linker"]:
            return "tur39",2,"Derece ve öbek sonunda yalın sıfat"
        if (v.pos=="ADV" and old["passive"] and p.tags==(P2,) and not f["base_forms"]
                and f["det"] and not f["owner"]):
            return "tur39",2,"Edilgen yüklem ve çekim desteği olmayan kişi rakibi"
        if v.pos=="NOUN" and p.suffix(P3) and f["left_linker"] and old["coord"] and f["full_forms"]>=2:
            return "bas39",3,"Edat sonrasında eş görevli ad ve çekim desteği"
    return "tur39",0,"Geniş öneri için bağımsız destek yetersiz"


def select(previous,option,mode):
    if mode not in NEW:
        raise ValueError(mode)
    floor={"dar39":3,"genis39":1}.get(mode,2)
    if option and (mode not in AXES or option["axis"]==mode) and (
            option["level"]>=floor or (mode=="ihtiyat39" and option["shadow"])):
        return [option["key"]],dict(level=option["level"],reason=option["reason"],tied=False)
    return previous,dict(level=0,reason="P538 ortak korundu",tied=False)


def decide(seq,row):
    base=row[BASE]
    prior=row[OLD]
    broad=row[WIDE]
    options=[]
    c={}
    status="aynı"
    if broad!=prior:
        status="ortak" if base==broad else "geniş"
        if base not in (prior,broad):
            raise ValueError("P538 kararları ikili karşılaştırmaya uygun değil")
        i=row["i"]
        c=environment(seq,i)
        f=row["facts33"]["signals"]
        root=row.get("facts34",{}).get("root",{})
        p,v=parse(prior+broad)
        shadow=False
        if base==broad:
            candidate=p.key
            axis,level,reason,shadow=strong_change(p,v,f,c,root)
        else:
            candidate=v.key
            axis,level,reason=weak_change(p,v,f,c,row["facts38"]["context"],root,seq[i]["raw"])
            if row["facts38"]["prior"] and level:
                level,reason=0,"Daha önceki bağımsız kural desteği korunuyor"
        allowed=candidate in row["candidates"] and (not row["allowed"] or candidate in row["allowed"])
        if allowed:
            options.append(dict(key=candidate,axis=axis,level=level,reason=reason,shadow=shadow))
        else:
            status="izin dışı"
    paths,rules={},{}
    for k in NEW:
        paths[k],rules[k]=select(base,options[0] if options else None,k)
    return dict(**paths,rule39=rules,facts39=dict(options=options,context=c,status=status))


def signals(row):
    """Kaynak, puanlama ve inceleme listeleri olmadan iki erteleme senaryosu."""
    current=row["ek39"]
    if len(current)!=1 or current==["!"] or not row["branch"]:
        return []
    flags=[]
    if current!=row["dar39"] or current!=row["genis39"] or current!=row["ihtiyat39"]:
        flags.append("yeni karar ayrılığı")
    if any(len(row[k])==1 and row[k]!=["!"] and row[k]!=current for k in HISTORY):
        flags.append("önceki tek öneri ayrılığı")
    return flags
