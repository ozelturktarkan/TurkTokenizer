"""Önceki değişimin biçim ve yerel bağlam kanıtına bak. Kaynak tercihi alınmaz."""
from experiments.p453_arac_adi.bag import lower
from experiments.p502_ortak_isaret_maliyeti.bag import adjacent
from experiments.p521_dort_dal_uyumu.bag import parse, owner, THIRD, NOUNS

MODES=("dar","yapi","baglam")
BOUNDARY={"ve","veya","yahut","fakat","ama","ancak","çünkü","ki","ise"}
DEGREE={"çok","daha","en","pek","oldukça","fazla"}
CA=("CONV_CASINA",)


def context(seq,i):
    def near(j):
        if not adjacent(seq,i,j):
            return []
        return parse(seq[j]["keys"])
    left,right=near(i-1),near(i+1)
    lword=lower(seq[i-1]["raw"]) if left else ""
    if right and lower(seq[i+1]["raw"]) in BOUNDARY:
        right=[]
    if lword in BOUNDARY:
        left=[]
    # En fazla beş bitişik sözcük. Bağlaç, yeni grup, noktalama veya ilk eylemde dur.
    distance=0
    predicate=""
    right_title=False
    for j in range(i+1,min(i+6,len(seq))):
        if not adjacent(seq,j-1,j) or lower(seq[j]["raw"]) in BOUNDARY:
            break
        choices=parse(seq[j]["keys"])
        if j==i+2:
            right_title=seq[j]["raw"][:1].isupper() and any(v.end=="PROPN" for v in choices)
        finite=[v for v in choices if v.finite() and "TAM_IMP" not in v.tags]
        derived=[v for v in choices if v.pos=="VERB" and any(
            tag.startswith(("PART_","CONV_","VN_")) for tag in v.tags)]
        command=[v for v in choices if v.finite() and "TAM_IMP" in v.tags and
                 any(tag in ("AGR_2_PLUR","AGR_2_PLUR_POLITE") for tag in v.tags)]
        if finite or derived or command:
            predicate="çekim" if finite else "fiilimsi" if derived else "emir"
            distance=j-i
            break
    start_name=bool(right and seq[i+1]["raw"][:1].isupper())
    noun=[v for v in right if v.end in NOUNS]
    return dict(degree=lword in DEGREE and bool(left),
        gen=any(owner(v) for v in left),
        adposition=any(v.pos==v.end=="ADP" and not v.tags for v in left),
        nominal=bool(noun),
        title=start_name,proper=start_name and any(v.end=="PROPN" for v in right),
        pair_title=start_name and right_title,
        possessive=any(set(v.tags)&THIRD for v in noun),
        case=any(v.tags and v.tags[-1] in ("CASE_ACC","CASE_DAT","CASE_LOC","CASE_ABL","CASE_INS")
                 for v in noun),
        gen_head=any(v.suffix("CASE_GEN") for v in noun),
        verbal=any(v.pos=="VERB" and any(t.startswith("VN_") for t in v.tags) for v in noun),
        predicate=predicate,distance=distance)


def structural(code,raw,all_paths,old,current):
    """Kök ve zincir aynı özgün yoldan gelmeli. Yüzey başına istisna listesi yok."""
    if code=="K15.3":
        if current.end=="ADV" and current.bare(raw):
            pron=[v for v in all_paths if v.pos==v.end=="PRON" and v.tags==("CASE_EQU",)
                  and v.lemma in {"ben","sen","biz","siz"} and any(
                  p.pos=="PRON" and p.lemma==v.lemma and p.tags==("DERIV_SIMILAR_CA",) for p in old)]
            if pron:
                return "zamir ve eşitlik hâli",pron
            negative=[v for v in old if v.pos=="NOUN" and v.end=="ADJ" and v.tags==("WITHOUT",*CA)]
            if negative:
                return "yoksunluk ve niteleme zinciri",negative
            # Fiilden -Ik türetimi de bulunan sıfatın tarz zarfı yolu.
            verbal=any(v.pos=="VERB" and v.tags==("V_IK",*CA) for v in old)
            manner=[v for v in all_paths if v.pos=="ADJ" and v.end=="ADV" and
                    v.tags==("DERIV_MANNER_CA",) and any(
                    p.pos=="ADJ" and p.lemma==v.lemma and p.tags==CA for p in old)]
            if verbal and manner:
                return "sıfat tabanından tarz zarfı",manner
        if current.end=="ADJ" and current.bare(raw) and raw[:1].isupper() and old and all(
                v.pos=="PROPN" and v.tags==("DERIV_SIMILAR_CA",) for v in old):
            return "özel ad tabanı ve eksiz özel ad",[v for v in all_paths if v.pos=="PROPN" and v.bare(raw)]
    return "",[]


def contextual(code,raw,all_paths,old,current,f):
    bare=[v for v in all_paths if v.bare(raw)]
    if code=="K15.3" and current.bare(raw):
        if current.pos=="ADJ" and raw[:1].isupper() and f["pair_title"]:
            return "bitişik büyük harfli ad öbeği",[v for v in bare if v.pos=="PROPN"]
        if current.pos=="ADV" and f["predicate"] and f["case"] and 1<f["distance"]<=4:
            simple=[v for v in old if v.pos==v.end=="ADJ" and v.tags==CA]
            if simple and len(old)==1:
                return "hâl ekli ad ve yakın eylem",simple
    if code=="K02.2" and current.pos=="NOUN" and current.bare(raw):
        adv=[v for v in bare if v.pos=="ADV"]
        adj=[v for v in bare if v.pos=="ADJ"]
        if adv and not adj and (f["degree"] or f["nominal"]):
            return "derece veya ad önünde eksiz zarf rakibi",adv
        if adj and not adv and (f["degree"] or (f["nominal"] and not f["possessive"])):
            return "derece veya ad önünde eksiz sıfat rakibi",adj
    if code=="K04.2" and current.pos in {"ADJ","DET"} and current.bare(raw):
        owned=[v for v in old if v.pos==v.end=="NOUN" and v.tags==("POSS_3_SING",)]
        if owned and f["gen"]:
            if f["adposition"] and f["predicate"]=="emir":
                return "ilgeç rakibi ve emir önünde nesne",[v for v in all_paths if v.pos==v.end=="NOUN"
                        and v.tags==("CASE_ACC",) and any(v.lemma==p.lemma for p in owned)]
            if f["verbal"] or f["pair_title"] or (raw[:1].isupper() and f["title"]):
                return "eylem adı veya başlık sınırında iyelik",owned
            if f["case"] and not f["possessive"] and f["distance"]>=2 and not f["adposition"]:
                return "sonraki adın bağımsız hâli ve eylem",owned
    return "",[]


def resolve(current,allowed,reason,options):
    keys=sorted({v.key for v in options})
    if len(keys)!=1 or (allowed and keys[0] not in allowed):
        return current,dict(reason=reason,options=keys,selected=False)
    return keys,dict(reason=reason,options=keys,selected=keys!=current)


def inspect(seq,i,code,baseline,dar,allowed):
    if baseline==dar:
        return dict(yapi=dar,baglam=dar)
    if not baseline or baseline==["!"] or len(dar)!=1 or dar==["!"]:
        raise ValueError("Dar karşılaştırma alanı")
    raw=seq[i]["raw"]
    candidates=parse(seq[i]["keys"])
    old=[v for v in candidates if v.key in baseline]
    selected=[v for v in candidates if v.key==dar[0]]
    if len(old)!=len(baseline) or len(selected)!=1:
        raise ValueError("Özgün aday kümesi")
    current=selected[0]
    f=context(seq,i)
    shape,first=resolve(dar,allowed,*structural(code,raw,candidates,old,current))
    # İkinci koşul yalnız ilk koşulun dokunmadığı yollara ek kanıt getirir.
    extra=("",[]) if first["selected"] else contextual(code,raw,candidates,old,current,f)
    final,second=resolve(shape,allowed,*extra)
    return dict(yapi=shape,baglam=final,signals=f,structure=first,context_rule=second)
