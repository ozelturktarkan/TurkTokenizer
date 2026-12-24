"""P523 kararları yalnız özgün adaylara, komşulara ve önceki kural yollarına bakar."""
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import parse, owner, THIRD, NOUNS
from experiments.p522_dar_baglam_denetimi.bag import context, resolve, BOUNDARY

MODES=("yapi","kanit","ek")
VOWELS="aeıioöuüâîû"
UNITS={"saniye","dakika","saat","gün","hafta","ay","yıl","litre","gram","metre","kilo"}


def neighbors(seq,i):
    """İki yanda aynı öbek içindeki ipuçları. Amaçları ayrı olduğu için ayrı alanlarda tutulur."""
    def window(step):
        for n in (1,2,3):
            j=i+step*n
            if not adjacent(seq,j-step,j) or lower(seq[j]["raw"]) in BOUNDARY:
                break
            yield seq[j]["raw"],parse(seq[j]["keys"])
    right=list(window(1))
    left=list(window(-1))
    def paths(side,n):
        return side[n-1][1] if n<=len(side) else []
    def word(side,n):
        return lower(side[n-1][0]) if n<=len(side) else ""
    def upper(n):
        return n<=len(right) and right[n-1][0][:1].isupper()
    a,b,c=(paths(right,n) for n in (1,2,3))
    f=context(seq,i)
    def noun(v):
        return v.pos==v.end=="NOUN"
    f.update(
        quantified=word(left,2) in {"bir","birden","daha"} and word(left,1)=="çok",
        demonstrative=word(left,1) in {"bu","şu","o"},
        true_owner=any(owner(v) for v in paths(left,1)) and not f["adposition"],
        infinitive=any(v.pos=="VERB" and v.tags[:1]==("INF_MAK",) for v in a),
        pred_nominal=any(v.pos=="VERB" and v.lemma=="ol" and v.end=="NOUN" and
                         v.tags[:2]==("VN_MA","POSS_3_SING") for v in a),
        titled_owner=upper(1) and upper(2) and
                     any(v.pos=="PROPN" and v.suffix("CASE_DAT") for v in b) and word(right,3)=="ait",
        titled_head=upper(1) and upper(2) and any(v.pos=="PROPN" and not v.tags for v in a)
                    and any(noun(v) and v.tags==("POSS_3_SING",) for v in b),
        unit=any(noun(v) and not v.tags and v.lemma in UNITS for v in a),
        instrumental=any(noun(v) and v.tags==("CASE_INS",) for v in a),
        plural_head=any(noun(v) and v.tags[:1]==("NUMBER_PL",) and v.tags[-1] in THIRD for v in a),
        noun_chain=all(any(noun(v) and not v.tags for v in sub) for sub in (a,b))
                   and any(noun(v) and v.tags==("POSS_3_SING",) for v in c),
        postpositional=any(noun(v) and v.suffix("CASE_DAT") for v in a) and
                       any(v.pos==v.end=="ADP" and not v.tags for v in b),
        bare_poss=any(noun(v) and v.tags==("POSS_3_SING",) for v in a),
        # Bağlaçtan sonraki okumalar görülmez. Sadece öbek sınırı kaydedilir.
        coordinated=bool(a) and adjacent(seq,i+1,i+2) and lower(seq[i+2]["raw"]) in {"ve","veya"})
    return f


def evidence(code,raw,choices,old,cur,f):
    """Daha dar koşul. Özgün yolun tek olması ve kişi kısıtını geçmesi ayrıca aranır."""
    if not cur.bare(raw):
        return "",[]
    bare=[v for v in choices if v.bare(raw)]
    adj=[v for v in bare if v.pos=="ADJ"]
    adv=[v for v in bare if v.pos=="ADV"]
    if code=="K15.3":
        if cur.pos=="ADV" and (f["predicate"] or f["infinitive"]):
            # Eksiz zarfı yalnız yakın bir eylem bulundu diye parçalama.
            # Aynı sıfat gövdesinde iki -CA çözümlemesi ve saydam yüzey arıyoruz.
            for_ca=[v for v in old if v.pos==v.end=="ADJ" and v.tags==("CONV_CASINA",)
                    and lower(raw)[:-2]==lower(v.lemma) and lower(raw)[-2:] in {"ca","ce","ça","çe"}
                    and any(w.pos=="ADJ" and w.lemma==v.lemma and w.end=="ADV"
                            and w.tags==("DERIV_MANNER_CA",) for w in choices)]
            if for_ca and all(v in for_ca or
                    (v.pos=="PROPN" and v.tags==("DERIV_SIMILAR_CA",) and
                     any(v.lemma==w.lemma for w in for_ca)) for v in old):
                strong=[v for v in for_ca if v.lemma and lower(v.lemma)[-1] not in VOWELS]
                if strong:
                    return "Ünsüzle biten sıfat, iki -CA yolu ve eylem",strong
                derived=[v for v in for_ca if any(w.pos=="NOUN" and w.end=="ADV" and
                         w.tags==("WITH","DERIV_MANNER_CA") and lower(v.lemma) in
                         {lower(w.lemma)+s for s in ("lı","li","lu","lü")} for w in choices)]
                if derived:
                    return "Ad, +lI, -CA ve eylem",derived
        if cur.pos=="ADJ" and raw[:1].isupper() and f["titled_head"]:
            return "Büyük harfli ad dizisi ve iyelikli son baş",[v for v in bare if v.pos=="PROPN"]
    if code=="K02.2" and cur.pos=="NOUN":
        degree=f["degree"] and not f["quantified"]
        if adv and not adj and (degree or f["nominal"]):
            return "Eksiz zarf ve derece veya ad",adv
        if adj and not adv:
            if degree:
                return "Nicelik öbeği dışında derece",adj
            if f["demonstrative"] and f["instrumental"] and f["predicate"]:
                return "İşaret sözü ve araç hâlli ad",adj
            if f["unit"] and len(old)>1 and all(v.tags==("POSS_1_SING",) for v in old):
                return "Ölçü birimi önünde niteleme",adj
    if code=="K04.2" and cur.pos=="ADJ":
        owned=[v for v in old if v.pos==v.end=="NOUN" and v.tags==("POSS_3_SING",)]
        if not owned:
            return "",[]
        if f["adposition"] and f["predicate"]=="emir" and not f["possessive"]:
            return "İlgeçten sonra emir nesnesi",[v for v in choices if v.pos==v.end=="NOUN"
                    and v.tags==("CASE_ACC",) and any(v.lemma==p.lemma for p in owned)]
        if f["true_owner"] and (f["pred_nominal"] or f["titled_owner"] or
                                (raw[:1].isupper() and f["title"] and (f["proper"] or f["gen_head"]))):
            return "Tamlayan ve bağımsız öbek başlangıcı",owned
        if adv and (f["plural_head"] or f["noun_chain"]):
            return "Çok türlü eksiz ad ve tamlama zinciri",[v for v in bare if v.pos=="NOUN"]
    return "",[]


def extension(code,raw,choices,old,cur,f):
    """Rakip başlar varken zayıf kanıtların maliyetini yalnız ek koşulda ölç."""
    if code=="K04.2" and cur.pos=="ADJ" and cur.bare(raw) and f["true_owner"]:
        owned=[v for v in old if v.pos==v.end=="NOUN" and v.tags==("POSS_3_SING",)]
        if f["postpositional"] or (f["bare_poss"] and f["coordinated"]):
            return "İlgeç öbeği veya sıralı iyelikli baş",owned
    return "",[]


def inspect(seq,i,code,baseline,dar,shape,allowed):
    if baseline==dar:
        if dar!=shape:
            raise ValueError("P522 kapsamı")
        return dict(kanit=shape,ek=shape)
    raw=seq[i]["raw"]
    choices=parse(seq[i]["keys"])
    old=[v for v in choices if v.key in baseline]
    chosen=[v for v in choices if v.key in shape]
    if len(old)!=len(baseline) or not old or len(shape)!=1 or len(chosen)!=1:
        raise ValueError("P523 özgün aday kümesi")
    facts=neighbors(seq,i)
    args=(code,raw,choices,old,chosen[0],facts)
    # P522 yapısal seçimi varsa iki koşul da onu korur. Kural hangi kararın doğru olduğunu bilmez.
    strong=("",[]) if shape!=dar else evidence(*args)
    primary,first=resolve(shape,allowed,*strong)
    weak=("",[]) if shape!=dar or first["selected"] else extension(*args)
    extra,second=resolve(primary,allowed,*weak)
    return dict(kanit=primary,ek=extra,proof=first,extension=second,features=facts)
