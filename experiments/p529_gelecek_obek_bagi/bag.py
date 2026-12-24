"""P529 · Sadece yerel ham metin, özgün adaylar ve önceki öneriler."""
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import chain, parse, THIRD
from experiments.p522_dar_baglam_denetimi.bag import BOUNDARY, resolve
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p527_gelecek_sifat_fiil.bag import eligible, QUESTIONS, TIME, DEICTIC
from experiments.p528_gelecek_yol_denetimi.bag import PERSON

MODES=("ek28","kapali29","bag29","dar29","ek29")
LOC_RULE="İyelikli tamlayan ve bulunma hâlindeki baş"
OFF_REASON="P528 bulunma gerekçesi kapalı"
PERSONAL={"POSS_2_SING","POSS_3_PLUR"}


def local(seq,i,cur,f):
    left=list(window(seq,i,-1,3))
    right=list(window(seq,i,1,5))
    (lword,l),(pword,_)=(left+[("",[])]*2)[:2]
    (s,a),(t,b),(_,c)=(right+[("",[])]*3)[:3]
    w,w2=lower(s),lower(t)
    def finite(v):
        return v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags
    def event(v):
        return v.pos=="VERB" and v.end in {"NOUN","ADJ","ADV"} and any(
            z.startswith(("PART_","VN_","INF_","CONV_")) for z in v.tags)
    def owned_event(v):
        return (v.pos=="VERB" and v.end=="NOUN" and len(v.tags)>=2 and
                v.tags[-2]=="VN_MA" and v.tags[-1] in THIRD)
    def owned_gen(v):
        return chain(v) and len(v.tags)>=2 and v.tags[-2] in THIRD and v.suffix("CASE_GEN")
    def complex_owner(v):
        return (v.pos==v.end=="NOUN" and len(v.tags)>=2 and v.tags[-1] in THIRD
                and all(tag.startswith("N_") for tag in v.tags[:-1]))
    def found(pred):
        return next((n for n,(_,vs) in enumerate(right,1) if any(pred(v) for v in vs)),0)

    # Konumlar yalnız aynı kesintisiz pencere içinde sayılır.
    head=found(chain)
    predicate=found(finite)
    dependent=found(event)
    boundary=lower(seq[i+1]["raw"]) if adjacent(seq,i,i+1) else ""
    subj=PERSON.get(lower(pword) if lower(lword) in {"de","da"} else lower(lword),"")
    qagr=sorted({v.tags[-1] for v in a if v.pos=="PART" and lower(v.lemma) in QUESTIONS
                 and v.end=="VERB" and len(v.tags)>=2 and v.tags[-2]=="COP_PRESENT"
                 and v.tags[-1].startswith("AGR_")})
    def first(raw):
        return raw[:1].isupper()
    return dict(left=lower(lword),right=w,second=w2,head=head,predicate=predicate,dependent=dependent,
        after_head=bool(head and predicate>head),after_event=bool(head and dependent>head),
        owned_left=any(owned_gen(v) for v in l),loc_head=any(chain(v) and v.suffix("CASE_LOC") for v in a),
        passive="VOICE_PASS" in cur.tags,ability="ABILITY" in cur.tags,
        nominal_event=any(owned_event(v) for v in b),
        next_participle=any(v.pos=="VERB" and v.end=="ADJ" and "PART_AN" in v.tags for v in c),
        lexical_owner=any(complex_owner(v) for v in a),
        right_vn=any(v.pos=="VERB" and v.end=="NOUN" and "VN_MA" in v.tags for v in a),
        left_part=any(v.pos=="VERB" and v.end=="ADJ" and "PART_DIK" in v.tags for v in l),
        rel_time=any(v.pos=="NOUN" and v.end=="ADJ" and lower(v.lemma) in TIME
                     and v.tags==("REL_KI_ADJ",) for v in a),
        coord=not right and boundary in {"ve","veya","yahut"},
        boundary=boundary if not right and boundary in BOUNDARY else "",
        question_person=qagr,subject=subj,
        agrees=bool(subj and qagr==[subj]),demonstrative=w in DEICTIC,
        name_switch=f["name"] and first(s) and not first(t) and bool(t),
        title_case=seq[i]["raw"].isupper() and first(s) and not s.isupper(),
        simple_name=first(s) and any(v.pos=="PROPN" and v.bare(s) for v in a),
        dative_left=any(chain(v) and v.suffix("CASE_DAT") for v in l),
        quantified=any(ch.isdigit() for ch in pword),
        outer_owner=any(owned_gen(v) for _,vs in left[1:] for v in vs),
        finite_now=any(finite(v) for v in a),
        object_event=any(event(v) and v.suffix("CASE_ACC") for v in l),
        bridge=f["bridge"],determiner=any(v.pos=="DET" and v.bare(s) for v in a))


def proposal(cur,current,raw,f,h,pool):
    finite=pool["finite"]
    nominal=[v for v in pool["nominal"] if v.tags==cur.tags and v.lemma==cur.lemma]
    lexical=[v for v in pool["other"] if v.pos=="NOUN" and v.bare(raw)]
    gen=[v for v in pool["other"] if v.pos==v.end=="NOUN" and v.tags==("CASE_GEN",)]
    person=f["person"]
    def keep(why):
        return 0,why,[]
    if current!=cur:
        # Kişi parçacığa geçtiğinde çekimsiz gövdeyi yalnız geniş karşılaştırmada sına.
        if (current in finite and not person and f["question"] and h["agrees"]
                and current.suffix("AGR_3_SING")):
            return 1,"Kişi soru parçacığında, sıfat-fiil karşılaştırması",[cur]
        if current in lexical and f["owned"]:
            return keep("İyelikli başla sözlük adı korunuyor")
        return keep("Önceki rakip için yeni karşı kanıt yok")

    if person=="POSS_2_SING" and gen and h["lexical_owner"] and not f["left_object"]:
        return 2,"Türemiş iyelikli adın ilgi ekli tamlayanı",gen
    if not person:
        if h["rel_time"]:
            return 2,"Zaman adına bağlı ilgi sıfatı",[v for v in pool["other"]
                    if v.pos=="ADJ" and v.bare(raw)]
        if lexical and not f["left_object"] and (h["right_vn"] or
                (h["left_part"] and h["right"]=="olan")):
            return 2,"Eylem adı veya iki sıfat-fiil arasında sözlük adı",lexical
        if f["time"] or f["manner"]:
            return keep("Zaman ve tarz öbeği")
        if h["coord"] and finite:
            return 1,"Bağlaçta kesilen yargı olasılığı",finite
        if f["wh"] and f["content"] and finite:
            return 2,"Soru sözü ve yargıyı aktaran içerik adı",finite
        if finite and h["simple_name"] and not f["owned"] and not h["quantified"]:
            if h["title_case"] or (h["dative_left"] and h["name_switch"] and not f["head2"]):
                return 2,"Başlık sonu ve yeni özel ad öbeği",finite
            if h["name_switch"] and not f["plural"] and not f["head2"] and not f["left_modifier"]:
                return 1,"Yeni ad öbeği ve yazım sınırı olasılığı",finite
        if finite and not h["head"] and not f["extended"] and not h["dependent"] and (
                h["finite_now"] or (h["predicate"]>1 and f["adjunct"])):
            return 1,"Ad başı olmadan başlayan ikinci yargı",finite
        return keep("Yalın gelecek biçiminde niteleme korunuyor")

    if h["coord"] and nominal and f["genitive"]:
        return 1,"Tamlayan ve bağlaç sınırı",nominal
    if person=="POSS_1_SING" and finite:
        if h["demonstrative"] and not f["left_owner"]:
            return 2,"Birinci kişi ve yeni işaret öbeği",finite
        if not f["left_owner"] and not f["content"] and not f["time"] and not f["manner"] and (
                h["determiner"] or h["after_head"] or f["name"] or f["adjunct"]):
            return 1,"Birinci kişi ve sağda ayrı öbek olasılığı",finite
    if nominal and person in PERSONAL:
        if h["after_head"] and (f["plural"] or f["case_head"]) and not f["time"]:
            return 2,"Kişi işareti ve çekimli baştan sonra ikinci yüklem",nominal
        if h["head"] and not f["time"] and (f["genitive"] or h["after_event"] or
                f["extended"] or f["plural"] or h["ability"]):
            return 1,"Kişi işaretiyle genişleyen veya çoğul öbek",nominal
    if nominal and person=="POSS_3_SING" and not f["time"] and not f["manner"]:
        if not h["bridge"] and ((h["outer_owner"] and h["object_event"]) or
                                (f["left_owner"] and f["relation"])):
            return 2,"Tamlayan ile ilgeç ya da belirtmeli fiilimsi",nominal
        if f["genitive"] and h["head"] and not h["bridge"] and not f["content"] and (
                h["after_head"] or (h["after_event"] and h["passive"])):
            return 1,"Tamlayan ve ad başından sonra yüklem veya fiilimsi",nominal
    if nominal and person=="POSS_2_PLUR" and h["head"] and not f["time"] and (
            h["after_event"] and f["plural"] and not f["owned"]):
        return 1,"İkinci çoğul kişi ve çoğul baştan sonra fiilimsi",nominal
    return keep("Sağ başla niteleme okuması korunuyor")


def decide_future(seq,i,base,previous,current,allowed,rivals,f,rule28):
    keys=set(seq[i]["keys"])
    pool=set(base).union(*rivals.values())
    if not (eligible("K16.2",base) and len(previous)==len(current)==1 and
            set(rivals)=={"finite","nominal","other"} and set(previous+current)<=pool<=keys):
        raise ValueError("P529 önceki aday yolu")
    cur,now=parse([base[0],current[0]])
    h=local(seq,i,cur,f)
    pair=bool(rule28 and rule28["selected"] and rule28["reason"]==LOC_RULE)
    if pair:
        # Önceki gerekçe yalnız P528'in bu değişimini yalıtmak için kullanılır.
        if not (current==base and previous[0] in rivals["nominal"] and h["owned_left"] and
                h["loc_head"] and f["person"]=="POSS_3_SING" and not f["owned"]):
            raise ValueError("Bulunma hâli kaydında tutarsızlık")
        if h["passive"] and h["nominal_event"] and h["next_participle"]:
            level,reason,options=3,"Edilgen gövde, bulunma başı ve iyelikli eylem adı zinciri",parse(previous)
        else:
            level,reason,options=0,"Bulunma başından sonraki fiilimsi zinciri eksik",[]
    else:
        level,reason,options=proposal(cur,now,seq[i]["raw"],f,h,{k:parse(v) for k,v in rivals.items()})
    choice,rule=resolve(current,allowed,reason,options)
    rule.update(level=level,locative=pair,blocked=bool(level and not rule["selected"]))
    return dict(kapali29=previous if pair else current,bag29=choice if level==3 else current,
                dar29=choice if level>=2 else current,ek29=choice,rule29=rule,facts29=h)
