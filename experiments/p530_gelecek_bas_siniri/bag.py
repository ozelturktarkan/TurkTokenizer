"""P530 · Dört gerekçeyi yerel aday yollarıyla yeniden değerlendir."""
from experiments.p453_arac_adi.bag import lower
from experiments.p521_dort_dal_uyumu.bag import chain, parse, THIRD, future_rivals
from experiments.p522_dar_baglam_denetimi.bag import DEGREE
from experiments.p526_obek_ve_rakip_yol.bag import window

MODES=("ek29","kapali30","iki30","dar30","ek30")
REASONS={
    "tamlayan":"Tamlayan ve ad başından sonra yüklem veya fiilimsi",
    "birinci":"Birinci kişi ve sağda ayrı öbek olasılığı",
    "mastar":"Tamlayan ile ilgeç ya da belirtmeli fiilimsi",
    "çoğul":"İkinci çoğul kişi ve çoğul baştan sonra fiilimsi",
}
BY_REASON={v:k for k,v in REASONS.items()}
TWO={"mastar","çoğul"}
PERSON={"tamlayan":"POSS_3_SING","birinci":"POSS_1_SING","mastar":"POSS_3_SING","çoğul":"POSS_2_PLUR"}


def active_rule(rule,old,current):
    if not rule or not rule["selected"] or old==current:
        return ""
    return BY_REASON.get(rule["reason"],"")


def evidence(seq,i):
    """Birleşik ek koşullarını hep aynı aday anahtarında doğrula."""
    left=list(window(seq,i,-1,3))
    right=list(window(seq,i,1,5))
    (lw,l),(_,ll)=(left+[("",[])]*2)[:2]
    (s,a),(t,b),(_,c),(_,d),(_,e)=(right+[("",[])]*5)[:5]

    def field(vs,accept):
        return sorted({v.key for v in vs if accept(v)})
    def finite(v):
        return v.pos=="VERB" and v.finite() and "TAM_IMP" not in v.tags
    def bare(vs,raw):
        return field(vs,lambda v:chain(v) and v.bare(raw))
    def case(vs,tag):
        return field(vs,lambda v:chain(v) and v.suffix(tag))
    def owned(vs,outer=""):
        def accepts(v):
            tags=v.tags
            if outer:
                if not v.suffix(outer):
                    return False
                tags=tags[:-1]
            return chain(v) and bool(tags) and tags[-1] in THIRD
        return field(vs,accepts)
    def nominal_object(v):
        return (v.end=="NOUN" and v.suffix("CASE_ACC") and
                any(tag.startswith(("VN_","PART_","INF_")) for tag in v.tags))
    def infinitive(v):
        return v.end=="NOUN" and v.suffix("INF_MAK")
    def modifier(v):
        return v.end in {"ADJ","DET"} and v.bare(t)

    # Sınırdan sonra sözcük alınmaz. Uzak fiilimsi doğrudan bağ sayılmaz.
    proof={
        "left_acc":case(l,"CASE_ACC"),"left_gen":case(l,"CASE_GEN"),
        "left_owned_gen":owned(l,"CASE_GEN"),
        "left_verbal_acc":field(l,nominal_object),
        "left_postposition":field(l,lambda v:v.pos=="ADP" and v.bare(lw)),
        "left_inf":field(ll,infinitive),
        "first_noun":bare(a,s),"first_acc":case(a,"CASE_ACC"),
        "first_dat":case(a,"CASE_DAT"),
        "first_gen":case(a,"CASE_GEN"),
        "first_plural_gen":field(a,lambda v:chain(v) and v.tags==("NUMBER_PL","CASE_GEN")),
        "first_verbal_noun":field(a,lambda v:v.end=="NOUN" and v.suffix("VN_MA")),
        "second_poss":owned(b),"second_poss_acc":owned(b,"CASE_ACC"),
        "second_inf":field(b,infinitive),"second_finite":field(b,finite),
        "second_passive":field(b,lambda v:finite(v) and "VOICE_PASS" in v.tags),
        "second_modifier":field(b,modifier),
        "third_finite":field(c,finite),"third_noun":field(c,chain),
        "third_verbal_noun":field(c,lambda v:v.end=="NOUN" and v.suffix("VN_MA")),
        "fourth_verbal_acc":field(d,nominal_object),"fifth_finite":field(e,finite),
    }
    # Genitif + iyelik ve eksiz ad + iyelik aynı biçimde değerlendirilmez.
    if proof["first_gen"] and (proof["second_poss"] or proof["second_poss_acc"]):
        link="ilgi–iyelik"
    elif proof["second_poss_acc"] and (proof["first_noun"] or proof["first_verbal_noun"]):
        link="belirtisiz tamlama ve dış belirtme"
    elif lower(s) in DEGREE and proof["second_modifier"] and proof["third_noun"]:
        link="derece ve niteleyici"
    elif proof["first_acc"] and proof["second_inf"]:
        link="belirtmeli ad ve mastar"
    elif proof["first_dat"] and proof["second_finite"]:
        link="yönelme ve yüklem"
    elif proof["first_noun"] and proof["second_passive"]:
        link="yalın ad ve edilgen yüklem"
    else:
        link="açık"
    return dict(left=lower(lw),right=[lower(raw) for raw,_ in right],link=link,
                proof={k:v for k,v in proof.items() if v})


def proposal(code,f):
    z=f["proof"]
    link=f["link"]
    if code=="mastar":
        if link=="belirtmeli ad ve mastar" and "left_verbal_acc" in z:
            return 2,"Soldaki fiilimsi nesnesi ve sağdaki belirtmeli ad ayrı"
    elif code=="çoğul":
        if link=="ilgi–iyelik" and "first_plural_gen" in z and "second_poss" in z:
            return 2,"Çoğul tamlayan ile iyelikli baş önce bağlanıyor"
    elif code=="birinci":
        if link=="derece ve niteleyici" and "fourth_verbal_acc" in z and "fifth_finite" in z:
            return 2,"Genişleyen ad öbeğini belirtmeli yan cümle izliyor"
    elif code=="tamlayan":
        if link=="belirtisiz tamlama ve dış belirtme" and "third_finite" in z:
            if "first_verbal_noun" in z and "left_postposition" in z and "left_inf" in z:
                return 2,"Mastar ve ilgeçten sonra sağda eylem adlı tamlama"
            if "first_noun" in z and "first_gen" not in z:
                return 2,"Yüklemin nesnesi sağdaki tam ad öbeği"
        if link=="yalın ad ve edilgen yüklem" and "left_acc" in z:
            return 1,"Solda nesne ve sağda edilgen yüklemin olası öznesi"
        if link=="yönelme ve yüklem" and "left_owned_gen" in z:
            return 1,"İyelikli tamlayan ile yönelmeli baş karşılaştırması"
    else:
        raise ValueError("P530 dört gerekçe")
    return 0,"Önceki yolu değiştirecek yerel kanıt yok"


def decide(seq,i,code,old,current,allowed):
    # P528 ve P529 aynı fiil gövdesindeki iki farklı özgün yolu önermiş olmalı.
    if (code not in REASONS or len(old)!=1 or len(current)!=1 or old==current or
            not set(old+current)<=set(seq[i]["keys"]) or
            (allowed and not set(old+current)<=set(allowed))):
        raise ValueError("P530 özgün aday ve kişi kısıtı")
    base,selected=parse(old+current)
    if (base.pos!="VERB" or base.end!="ADJ" or
            base.tags[-2:]!=("PART_FUT",PERSON[code])):
        raise ValueError("P530 sıfat-fiil ve kişi zinciri")
    finite,nominal=future_rivals(base,[selected])
    if not (finite if code=="birinci" else nominal):
        raise ValueError("P530 önceki kararın kökü, çatısı veya kişisi")
    facts=evidence(seq,i)
    level,why=proposal(code,facts)
    return dict(kapali30=old,iki30=old if code in TWO else current,
                dar30=old if level==2 else current,ek30=old if level else current,
                rule30=dict(code=code,level=level,reason=why),facts30=facts)
