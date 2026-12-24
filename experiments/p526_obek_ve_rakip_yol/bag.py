"""P526 · Yalnız mevcut P21 yolları ile sınırlı öbek ve rakip yol denetimi."""
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import parse, chain, owner, THIRD, NOUNS
from experiments.p522_dar_baglam_denetimi.bag import BOUNDARY, DEGREE, resolve

MODES=("ek25","dar26","ek26")
DEMONSTRATIVES={"o","şu","bu"}
LINKERS={"için","gibi","üzere","göre","ile","kadar"}


def window(seq,i,step,stop):
    for distance in range(1,stop+1):
        j=i+distance*step
        if not adjacent(seq,j-step,j) or lower(seq[j]["raw"]) in BOUNDARY:
            break
        yield seq[j]["raw"],parse(seq[j]["keys"])


def features(seq,i):
    left=list(window(seq,i,-1,2))
    right=list(window(seq,i,1,4))
    (lw,l),(lw2,ll)=(left+[("",[])]*2)[:2]
    (s,a),(t,b),(u,c),(_,d)=(right+[("",[])]*4)[:4]
    w,w2,w3=map(lower,(s,t,u))

    def bare(vs,word,pos):
        return any(x.pos==pos and x.bare(word) for x in vs)
    def nominal(v):
        if chain(v):
            return True
        if v.pos!="VERB" or v.end!="NOUN":
            return False
        # Bir ad-fiilin üzerindeki çoğul ve hâl ekleri aynı yolda olmalı.
        return any(t.startswith(("VN_","INF_")) and v.tags[j+1:j+2]==("NUMBER_PL",)
                   and all(q.startswith(("CASE_","POSS_")) for q in v.tags[j+2:])
                   for j,t in enumerate(v.tags))
    def have(vs):
        return any(nominal(x) for x in vs)
    def role(vs,tag):
        return any(nominal(x) and x.suffix(tag) for x in vs)
    def predicate(vs):
        return any(x.pos=="VERB" and x.finite() and "TAM_IMP" not in x.tags for x in vs)
    def name(vs,raw):
        return raw[:1].isupper() and any(x.pos=="PROPN" and chain(x) for x in vs)
    def adp(vs,raw):
        return bare(vs,raw,"ADP")
    def action(vs):
        return any(x.pos=="VERB" and x.end=="NOUN" and
                   any(t.startswith(("VN_","INF_")) for t in x.tags) for x in vs)
    def copula(vs):
        return any(x.pos=="VERB" and x.lemma=="ol" and any(
            t.startswith("PART_") or t=="POLARITY_NEG" for t in x.tags) for x in vs)
    def command(vs):
        return any(x.pos=="VERB" and "TAM_IMP" in x.tags for x in vs)
    def plural(vs):
        return any(nominal(x) and "NUMBER_PL" in x.tags for x in vs)
    return dict(left=lower(lw),before=lower(lw2),right=w,right2=w2,right3=w3,
        gen=any(owner(x) for x in l),adp_left=adp(l,lw),post=adp(a,s),
        purpose=adp(l,lw) and action(ll),demo=lower(lw) in DEMONSTRATIVES,
        demo_before=lower(lw2) in DEMONSTRATIVES,adj_left=bare(l,lw,"ADJ"),
        nominal=have(a),plural=plural(a),abl=role(a,"CASE_ABL"),dat2=role(b,"CASE_DAT"),
        finite=predicate(a),later=any(predicate(vs) for vs in (b,c,d)),
        imperative=any(command(vs) for vs in (a,b,c)),
        adverb=bare(a,s,"ADV"),adj=bare(a,s,"ADJ"),verbal=action(a),
        cop=copula(a),cop2=copula(b),degree=w in DEGREE,
        degree_head=w in DEGREE and w2 in DEGREE and have(c),
        det=bare(a,s,"DET"),det_adj=bare(a,s,"DET") and bare(b,t,"ADJ") and have(c),
        adj_det=bare(a,s,"ADJ") and bare(b,t,"DET") and have(c),
        vn_head=action(a) and have(b) and any(chain(x) and any(q in THIRD for q in x.tags) for x in b),
        title=name(l,lw) or name(a,s),repeat=w==lower(seq[i]["raw"]) and bool(w),
        as_role=any(x.pos=="VERB" and x.lemma=="ol" and any(t.startswith("CONV_") for t in x.tags) for x in a))


def decide(code,old,now,paths,raw,f):
    bare=[x for x in paths if x.bare(raw)]
    common=[x for x in bare if x.pos=="NOUN"]
    adj=[x for x in bare if x.pos=="ADJ"]
    if code=="K16.2" and old.pos=="VERB" and old.end=="ADJ" and "PART_FUT" in old.tags:
        if old.lemma!=now.lemma or now.pos!="VERB":
            return 0,"Gelecek kökü değişik",[]
        if now.end=="VERB" and "TAM_FUT" in now.tags:
            if f["plural"] and not f["post"]:
                strong=f["later"] or not f["finite"]
                return (2 if strong else 1),"Çoğul ad başı ve çekimli fiil rakibi",[old]
            if f["degree_head"] or f["adj_det"]:
                return (2 if f["degree_head"] else 1),"Araya niteleyici giren ad öbeği",[old]
            if f["nominal"] and f["later"] and not f["finite"]:
                return 1,"Ad başından sonra ayrı yüklem",[old]
        if now.end=="NOUN" and now.tags==old.tags and f["verbal"]:
            if f["plural"] and f["abl"] and f["later"]:
                return 2,"Çoğul ve ayrılma hâli taşıyan eylem adı",[old]
            if f["vn_head"]:
                return 1,"Eylem adı ile iyelikli baş",[old]
        return 0,"Gelecek için ek baş kanıtı yok",[]

    if code=="K04.2" and old.tags and old.tags[-1] in THIRD and f["gen"]:
        if now.suffix("CASE_ACC") and now.pos==old.pos and now.lemma==old.lemma:
            if f["adp_left"]:
                if f["adj_left"] and f["demo_before"] and f["left"] not in LINKERS:
                    return 2,"İşaret sözü ve ilgi ekli adın ilgeç rakibi",[old]
                if adj and f["det_adj"]:
                    return 2,"İlgeç sonrasında belirleyici ve sıfatla genişleyen baş",adj
                if common and f["as_role"]:
                    return 2,"Eksiz ad ve ol- zarf-fiili",common
                if f["cop"]:
                    return 2,"Ol- ile kurulan iyelikli baş",[old]
                if common and raw[:1].isupper() and f["finite"] and not f["imperative"]:
                    return 1,"Yüklem önünde eksiz ad ve büyük harf",common
                if f["imperative"] or f["purpose"]:
                    return 0,"Amaç öbeği veya emirle nesne okumasını koru",[]
                if f["adj"] and f["cop2"]:
                    return 1,"Sıfat ve ol- öncesinde iyelik",[old]
            return 0,"Belirtme yolunu değiştirecek kanıt yok",[]
        if now.pos=="ADJ" and now.bare(raw) and not f["adp_left"]:
            if f["degree"] and f["right2"] and not f["det_adj"] and not f["plural"]:
                return 2,"Tamlayandan sonra derece sözüyle başlayan yüklem",[old]
            if f["post"] and f["right"] in LINKERS:
                return 2,"Tamlananı izleyen ilgeç",[old]
            if f["cop"] and f["finite"]:
                return 2,"Tamlananı izleyen olumsuz yüklem",[old]
        return 0,"İyelik bağlantısında ek kanıt yok",[]

    if code=="K02.2":
        if now.pos=="ADJ" and now.bare(raw):
            if old.suffix("CASE_ABL") and f["abl"] and f["dat2"]:
                return 2,"Ardışık ayrılma ve yönelme öbekleri",[old]
            part=[x for x in paths if x.pos=="VERB" and x.end=="ADJ" and x.tags==("PART_AN",)]
            if part and f["nominal"] and not f["finite"] and old.tags[:1]==("POSS_2_SING",):
                return 2,"Kişi dayanağı olmayan okumaya karşı sıfat-fiil",part
        if now.pos=="NOUN" and now.bare(raw) and adj and f["demo"] and f["abl"] and f["later"]:
            return 2,"İşaret sözü ile çekimli ad arasında sıfat",adj
        return 0,"Ad türünü değiştirecek kanıt yok",[]

    if code=="K15.3":
        if now.pos=="PROPN" and now.bare(raw) and common:
            if f["repeat"] and adj:
                return 1,"İkileme içindeki eksiz niteleyici",adj
            if f["title"] and not f["repeat"]:
                return 2,"Kişi adıyla yan yana gelen unvan olasılığı",common
        if now.pos=="NOUN" and now.suffix("CASE_EQU") and f["verbal"]:
            dat=[x for x in paths if x.pos==x.end=="NOUN" and x.tags==("CASE_DAT",)
                 and x.lemma!=now.lemma and lower(x.lemma).endswith("ç")]
            if dat:
                return 2,"Eylem adı önünde ç yumuşaması ve yönelme",dat
        return 0,"Eşitlik veya benzerlik yolunu koru",[]
    return 0,"Ek kanıt yok",[]


def refine(seq,i,code,original,baseline,allowed):
    raw=seq[i]["raw"]
    paths=parse(seq[i]["keys"])
    bykey={v.key:v for v in paths}
    if len(original)!=1 or len(baseline)!=1 or original==baseline or not set(original+baseline)<=bykey.keys():
        raise ValueError("P526 iki farklı özgün yol gerektirir")
    facts=features(seq,i)
    level,reason,options=decide(code,bykey[original[0]],bykey[baseline[0]],paths,raw,facts)
    choice,rule=resolve(baseline,allowed,reason,options)
    rule["level"]=level
    return dict(dar26=choice if level==2 else baseline,ek26=choice,rule26=rule,facts26=facts)
