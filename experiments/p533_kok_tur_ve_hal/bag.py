"""P533. Özgün adaylar ve komşular üstünde dört bağımsız karşılaştırma."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import NOUNS, THIRD, chain, owner, parse
from experiments.p522_dar_baglam_denetimi.bag import DEGREE
from experiments.p526_obek_ve_rakip_yol.bag import window, LINKERS

BRANCHES=("K02.2","K04.2")
AXES=("eksiz33","ekli33","tur33","hal33")
MODES=("ek32",*AXES,"dar33","ek33")
P3="POSS_3_SING"
ACC="CASE_ACC"
GEN="CASE_GEN"
NOMINAL={"VN_IS","VN_MA","A_NESS"}
OUTER={"NUMBER_PL","CASE_ACC","CASE_GEN","CASE_INS","CASE_LOC","CASE_ABL","CASE_DAT"}


def applicable(branch,old):
    return branch in BRANCHES and len(old)==1 and old!=["!"]


def nominal_clause(v):
    # Üçüncü kişi ile fiilimsi aynı çözümleme yolunda bulunmalı.
    if v.pos!="VERB" or v.end not in {"ADJ","NOUN"} or "VOICE_PASS" in v.tags:
        return False
    return any(tag.startswith(("VN_","PART_")) and j+1<len(v.tags)
               and v.tags[j+1] in THIRD for j,tag in enumerate(v.tags))


def signals(seq,i,base,support):
    left=list(window(seq,i,-1,2))
    right=list(window(seq,i,1,2))
    (lw,l),(_,p)=(left+[("",[])]*2)[:2]
    (rw,r),(_,s)=(right+[("",[])]*2)[:2]
    det=any(v.end=="DET" and v.bare(lw) for v in l)
    gen=any(owner(v) for v in l)
    finite=any(v.finite() for v in r)
    head=any(chain(v) for v in r) and not finite
    attr=any(v.end=="ADJ" and v.bare(rw) for v in r)
    compound=head and any(chain(v) and THIRD.intersection(v.tags) for v in r)
    gen_only=gen and not any(v.bare(lw) or v.finite() for v in l)
    # Yalnız tek bir açık zarf arasından yönetici fiilimsiye uzan.
    adverb=any(v.bare(rw) and v.end=="ADV" for v in r) and not head and not finite
    clause=any(nominal_clause(v) for v in r)
    through=adverb and any(nominal_clause(v) for v in s)
    becoming=any(v.pos=="VERB" and lower(v.lemma)=="ol" and v.tags for v in r)
    noun_after=attr and any(chain(v) for v in s) and not any(v.finite() for v in s)
    # Ad kökünün farklı çekimlerle desteklenmesi. Yalnız TRAIN adaylarından.
    raw=seq[i]["raw"]
    return dict(det=det,owner=gen,clear_owner=gen_only,head=head,compound=compound,
                degree=lower(lw) in DEGREE,attr_head=noun_after,finite=finite,
                adv_verb=adverb and any(v.finite() for v in s),clause=clause,through=through,
                becoming=becoming,modifier=any(v.pos=="VERB" and v.end=="ADJ" and
                    any(q.startswith("PART_") for q in v.tags) for v in l),
                linker=lower(rw) in LINKERS or any(v.bare(rw) and v.end=="ADP" for v in r),
                left_linker=lower(lw) in LINKERS,
                adjective=any(v.bare(lw) and v.end=="ADJ" for v in l),
                first=lower(lw)=="ben" and any(v.bare(lw) and v.pos=="PRON" for v in l),
                pronoun=any(v.bare(lw) and v.pos=="PRON" for v in l),
                next_pronoun=any(v.bare(rw) and v.pos=="PRON" for v in r),
                existential=lower(rw) in {"var","yok"},
                predicate=bool(r) and any(v.finite() and "VOICE_PASS" not in v.tags for v in r),
                left_object=any(v.suffix(ACC) and v.end in NOUNS|{"PRON"} for v in l),
                left_gen=any(owner(v) for v in p),
                postpositional=lower(rw) in {"yüzünden","sayesinde","gereği","karşısında"},
                end_of_sentence=i+1==len(seq) or seq[i+1]["raw"] in {".","!","?","…"},
                apostrophe=any(c in raw for c in "'’"),base_forms=support.get(lower(base.lemma),0),
                full_forms=support.get(lower(raw),0))


def proposal(base,v,raw,f):
    """Bir kanıt ancak tüm özellikler aynı adayda bir araya gelirse oy verir."""
    if v.key==base.key or not v.lemma or not chain(base):
        return None
    same=base.lemma==v.lemma
    def vote(axis,level,reason):
        return dict(mode=axis,key=v.key,level=level,reason=reason)
    # Eksiz biçim. Bir hâl yöneten edat önünde yüzey benzerliği yetmez.
    if v.bare(raw) and base.tags and not f["linker"] and not f["left_linker"]:
        axis="tur33" if same else "eksiz33"
        if v.pos=="ADJ" and (f["head"] or f["attr_head"] or f["becoming"]):
            strong=f["degree"] or f["becoming"] or (f["det"] and f["head"] and not f["compound"])
            return vote(axis,2 if strong else 1,"Ön niteleyici veya ol- ile sıfat")
        if v.pos=="NOUN" and not same:
            if f["compound"] and (f["owner"] or f["det"]):
                return vote(axis,2 if f["full_forms"]>=2 else 1,"İyelikli baş önünde eksiz ad")
            if f["det"] and not f["owner"] and f["full_forms"]>=2 and f["base_forms"]<2 and (
                    f["existential"] or f["end_of_sentence"] or f["finite"]):
                return vote(axis,1,"Belirleyici ve ayrı çekimlerle destekli ad")
        if v.pos=="ADV" and f["next_pronoun"] and (f["det"] or f["degree"]):
            return vote(axis,1,"Zamir önünde eksiz zarf olasılığı")
    # Kaynak türü ve dış çekimi koruyan türetim. Ekler parçalanıp birleştirilmez.
    if not same and v.end=="NOUN" and v.tags and v.tags[0] in NOMINAL:
        deriv=v.tags[0]
        if v.pos!=("ADJ" if deriv=="A_NESS" else "VERB"):
            return None
        if base.tags and v.tags[1:]==base.tags and all(
                z in OUTER or z.startswith("POSS_") for z in base.tags):
            if f["left_linker"] or f["linker"]:
                return None
            marked=f["owner"] and base.tags[0] in THIRD
            if f["det"] or marked or f["adjective"] or f["degree"] or f["left_object"]:
                strong=(deriv=="VN_IS" and f["det"] and base.tags[-1] in {"CASE_LOC","CASE_INS"}
                        or deriv=="A_NESS" and f["det"] and base.tags==("NUMBER_PL",)
                        or deriv=="VN_MA" and f["left_object"] and not f["owner"])
                return vote("ekli33",2 if strong else 1,deriv+" ve aynı dış çekim")
        if v.tags==("VN_MA",) and f["det"] and base.tags==("CASE_DAT",) and f["compound"]:
            return vote("ekli33",1,"İyelikli baş önünde eylem adı")
    if not same and v.finite() and f["end_of_sentence"] and not f["owner"] and not f["head"]:
        if "TAM_AOR" in v.tags and base.tags==("NUMBER_PL",) and (f["pronoun"] or f["left_object"]):
            return vote("ekli33",1,"Cümle sonunda geniş zaman ve çoğul ayrımı")
    if not same:
        return None
    # Aynı kökün başka türdeki çözümü.
    if v.pos=="ADJ" and v.end=="NOUN" and v.tags==("ZERO_NOUN",)+base.tags and base.tags:
        if f["degree"] or (f["owner"] and base.tags[0] in THIRD and
                           (f["postpositional"] or f["end_of_sentence"])):
            return vote("tur33",2 if f["degree"] else 1,"Derece veya iyelikle adlaşmış sıfat")
    if v.pos=="PRON" and v.end=="PRON" and v.tags==(ACC,) and lower(v.lemma) in {"ben","sen"}:
        if f["predicate"] or f["clause"] or f["adv_verb"]:
            return vote("tur33",2,"Eyleme bağlı kişi zamiri")
    if v.pos=="VERB" and v.end=="NOUN" and v.tags==("VN_MA",) and (
            base.tags==("POSS_1_SING","CASE_DAT") and f["det"] and not f["left_gen"]):
        return vote("tur33",2 if f["compound"] else 1,"Belirleyiciden sonra eylem adı")
    if v.pos=="NOUN" and v.end=="VERB" and v.tags==("COP_PRESENT","AGR_1_SING") and (
            base.tags==("POSS_1_SING",) and f["first"] and f["end_of_sentence"]):
        return vote("tur33",2,"Birinci kişi özne ve ad yüklemi")
    # İyelik ve belirtme yalnız aynı kök, aynı tür ve aynı iç çekimde rakip.
    if not chain(v) or base.pos!=v.pos or base.end!=v.end or base.tags[:-1]!=v.tags[:-1]:
        return None
    if base.suffix(P3) and v.suffix(ACC):
        if f["linker"] or f["left_linker"] or f["becoming"] or f["postpositional"]:
            return None
        if f["owner"] and (f["clause"] or f["through"]):
            return vote("hal33",2 if f["clear_owner"] and f["clause"] else 1,
                        "Tamlayan sağdaki iyelikli fiilimsiye bağlanabilir")
        if f["modifier"] and f["predicate"] and not f["clear_owner"]:
            return vote("hal33",1,"Sıfat-fiil ile yüklem arasındaki nesne")
        if v.pos=="PROPN" and f["apostrophe"] and f["predicate"] and not f["owner"]:
            return vote("hal33",2,"Kesmeli özel ad ve etken yüklem")
    if base.suffix(ACC) and v.suffix(P3) and f["clear_owner"] and not (
            f["clause"] or f["through"] or f["left_linker"] or f["predicate"]):
        if f["postpositional"] or f["becoming"] or f["end_of_sentence"] or f["existential"]:
            return vote("hal33",2 if f["postpositional"] else 1,"Açık tamlayan ve iyelikli baş")
    return None


def resolve(votes,old,mode):
    pool=[z for z in votes if (mode==z["mode"] or mode in ("dar33","ek33"))
          and z["level"]>=(2 if mode=="dar33" else 1)]
    top=max((z["level"] for z in pool),default=0)
    best=[z for z in pool if z["level"]==top]
    rivals=sorted({z["key"] for z in best})
    if len(rivals)==1:
        reason=" + ".join(sorted({z["reason"] for z in best}))
        return rivals,dict(level=top,tied=False,reason=reason)
    return old,dict(level=top,tied=bool(rivals),reason="Eşit kanıt" if rivals else "Yetersiz kanıt")


def choose(seq,i,old,allowed,support):
    raw=seq[i]["raw"]
    base,=parse(old)
    f=signals(seq,i,base,support)
    votes=[]
    for v in parse(sorted(set(seq[i]["keys"]))):
        if allowed and v.key not in allowed:
            continue
        z=proposal(base,v,raw,f)
        if z:
            votes.append(z)
    paths,decisions={},{}
    for mode in MODES[1:]:
        paths[mode],decisions[mode]=resolve(votes,old,mode)
    return dict(**paths,rule33=decisions,facts33=dict(signals=f,votes=votes))
