"""P528 · Yalnız metin, önceki karar ve donmuş aday yolları."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import parse, chain, THIRD
from experiments.p522_dar_baglam_denetimi.bag import resolve
from experiments.p526_obek_ve_rakip_yol.bag import window
from experiments.p527_gelecek_sifat_fiil.bag import eligible, QUESTIONS, WH, CONTENT

MODES=("ek27","dar28","ek28")
FAMILIES={"finite":"çekimli","nominal":"adlaşmış","other":"farklı kök"}
DAYS={"pazartesi","salı","çarşamba","perşembe","cuma","cumartesi","pazar"}
PERSON={"ben":"AGR_1_SING","sen":"AGR_2_SING","biz":"AGR_1_PLUR","siz":"AGR_2_PLUR"}


def evidence(seq,i,prior):
    left=list(window(seq,i,-1,4))
    right=list(window(seq,i,1,4))
    (lw,l),(pw,_)=(left+[("",[])]*2)[:2]
    (s,a),(t,b),(_,c)=(right+[("",[])]*3)[:3]
    left_raw=lw
    lw,pw,w,w2=map(lower,(lw,pw,s,t))
    def nominal(vs,*tail):
        return any(chain(v) and (not tail or v.tags[-len(tail):]==tail) for v in vs)
    def event(vs,acc=False):
        return any(v.pos=="VERB" and v.end in {"ADJ","NOUN"}
                   and any(z.startswith(("PART_","INF_","VN_")) for z in v.tags)
                   and (not acc or v.suffix("CASE_ACC")) for v in vs)
    def agent(vs):
        return any(v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags for v in vs)
    def owned_case(v,case):
        return chain(v) and len(v.tags)>=2 and v.tags[-2] in THIRD and v.suffix(case)
    # Soru parçacığının kendi çekimini benzer yazımlı ad yolundan ayır.
    agr=sorted({tag for v in a if v.pos=="PART" and lower(v.lemma) in QUESTIONS
                for tag in v.tags if tag.startswith("AGR_")})
    subject=PERSON.get(pw if lw in {"de","da"} else lw,"")
    question_agreement=("uyumlu" if subject in agr else "uyuşmaz" if subject and agr else "açık")
    return dict(left=lw,right=w,second=w2,question_person=agr,subject=subject,
        agreement=question_agreement,ablative=nominal(l,"CASE_ABL"),
        source_locative=nominal(l,"CASE_LOC"),poss_gen=any(owned_case(v,"CASE_GEN") for v in l),
        second_person=any(lower(raw) in {"sen","senin","siz","sizin"} for raw,_ in left),
        quantified=any(ch.isdigit() for ch in pw) or any(v.end=="NUM" for _,vs in left[1:2] for v in vs),
        modifier=prior["left_modifier"] or any(v.end=="ADJ" and "WITHOUT" in v.tags for v in l),
        left_participle=any(v.end=="ADJ" and any(z.startswith("PART_") for z in v.tags) for v in l),
        weekday=w in DAYS and nominal(a),acc=nominal(a,"CASE_ACC"),
        head_locative=nominal(a,"CASE_LOC"),plural_acc=nominal(a,"NUMBER_PL","CASE_ACC"),
        content_dat=any(lower(v.lemma) in CONTENT and owned_case(v,"CASE_DAT") for v in a),
        command=any(v.pos=="VERB" and "TAM_IMP" in v.tags and v.suffix("AGR_2_PLUR") for v in a),
        second_gen=any(v.pos=="PROPN" and owned_case(v,"CASE_GEN") for v in b),second_finite=agent(b),
        second_event=event(b),second_object_event=event(b,True),third_object_event=event(c,True),
        second_inf=any(v.pos=="VERB" and v.end=="NOUN" and
                       any(z.startswith("INF_") for z in v.tags) for v in b),
        question_word=w2 in WH,left_bare=any(chain(v) and v.bare(left_raw) for v in l))


def proposal(cur,old,raw,f,h,pools):
    # Dar koşul 2, ek koşul 1 veya 2. Çelişki varsa tek aday uydurma.
    def keep(why):
        return 0,why,[]
    def back(level,why):
        return level,why,[cur]
    def noun(*tags):
        return [v for v in pools["other"] if v.pos==v.end=="NOUN" and v.tags==tags]
    def nominal(*tags):
        return [v for v in pools["nominal"] if v.lemma==cur.lemma and v.tags==tags]
    tail=f["person"]
    if old in pools["finite"]:
        if f["question"]:
            return keep("Soru kişisi parçacıkta, çekimli yol korunuyor" if h["question_person"]
                        else "Soru parçacığı, kişi açık")
        if f["report"] or f["wh"]:
            return keep("Aktarım veya soru sözü")
        if f["names"] and h["ablative"] and "VOICE_PASS" in cur.tags and h["second_gen"]:
            return back(2,"Ayrılma, edilgen fiil ve ilgi ekli özel ad öbeği")
        return keep("Bağımsız çekimi engelleyecek kanıt yok")

    if old in pools["other"] and old.pos=="NOUN" and old.bare(raw):
        if f["relation"] or h["command"]:
            return keep("İlgeç veya emir önünde ad")
        if h["weekday"] or (h["quantified"] and f["names"] and h["left_bare"]):
            return back(2,"Takvim başı veya miktardan sonraki özel ad sınırı")
        if h["ablative"] and f["head"] and (h["acc"] or not f["owned"]):
            return back(2,"Ayrılma tümleci ve sağdaki ad")
        if h["modifier"]:
            return keep("Sol niteleyici sözlük adını destekliyor")
        if h["plural_acc"] and f["later"] and not h["source_locative"]:
            return back(1,"Çoğul nesne ve sonraki yüklem")
        if f["owned"]:
            return keep("İyelikli başla ad tamlaması olası")
        if h["source_locative"] and f["head"]:
            return back(2,"Bulunma tümleci ve iyeliksiz baş")
        if f["head"] and (not h["left"] or f["names"] or (f["case_head"] and not f["bridge"])):
            return back(1,"Eksiz ad için tamlama veya sol niteleyici desteği zayıf")
        return keep("Sözlük adına karşı yeterli bağ yok")

    if old in pools["other"] and old.tags==("CASE_GEN",):
        if tail=="POSS_2_SING" and h["acc"] and h["second_finite"] and not f["plural"] and (
                h["second_person"] or h["source_locative"]):
            return 1,"Yer veya kişi, belirtmeli nesne ve yüklem",nominal(*cur.tags)
        return keep("İlgi ekli sözlük adı korunuyor")

    if old in pools["nominal"]:
        if tail=="POSS_3_PLUR":
            if f["particle"] and h["left_participle"] and h["second_object_event"]:
                return 2,"Solda sıfat-fiil, sağda parçacık ve belirtmeli eylem adı",noun("NUMBER_PL","CASE_ACC")
            if f["adjunct"] and not f["bridge"] and h["second_event"] and not f["genitive"]:
                return 2,"Zarf ve fiilimsi önünde çoğul nesne",nominal(*cur.tags[:-1],"NUMBER_PL","CASE_ACC")
            return keep("Adın çokluğu ile iyelik çokluğu ayrışmadı")
        if tail=="POSS_2_SING" and not h["second_person"]:
            if f["particle"] and h["question_word"] and h["third_object_event"]:
                return 2,"Parçacık ve soru sözü ardından belirtmeli yan cümle",noun("CASE_GEN")
            if f["head"] and not f["case_head"] and f["head2"] and not f["owned"]:
                return 1,"İç içe tamlama ve ikinci konumda iyelik",noun("CASE_GEN")
        if tail=="POSS_3_SING":
            if h["acc"] and h["second_inf"] and not f["owned"]:
                return back(2,"Belirtmeli ad ve mastar bağı")
            if h["poss_gen"] and h["head_locative"] and not f["owned"]:
                return back(1,"İyelikli tamlayan ve bulunma hâlindeki baş")
            if h["content_dat"] and h["second_finite"] and not f["left_owner"] and "ABILITY" not in cur.tags:
                return back(1,"Yönelmeli içerik adı ve çekimli yüklem")
        return keep("Adlaşmayı geçersiz kılacak ek kanıt yok")
    return keep("Farklı kök ve tür için ek dayanak yok")


def refine_change(seq,i,base,previous,allowed,rivals,prior):
    keys=set(seq[i]["keys"])
    if not eligible("K16.2",base) or len(previous)!=1 or base==previous or not (
            {base[0],previous[0]}<=keys and set(rivals)==set(FAMILIES)
            and set().union(*rivals.values())<=keys and
            sum(previous[0] in values for values in rivals.values())==1):
        raise ValueError("P528 önceki yol veya rakip havuzu")
    cur,old=parse([base[0],previous[0]])
    pools={name:parse(values) for name,values in rivals.items()}
    h=evidence(seq,i,prior)
    level,why,options=proposal(cur,old,seq[i]["raw"],prior,h,pools)
    choice,rule=resolve(previous,allowed,why,options)
    rule.update(level=level,blocked=bool(level and not rule["selected"]),
                family=next(FAMILIES[k] for k,vs in pools.items() if old in vs))
    return dict(dar28=choice if level==2 else previous,ek28=choice,rule28=rule,facts28=h)
