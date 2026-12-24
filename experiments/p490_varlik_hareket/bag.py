"""Var kökünün hareket ve varlık okumalarına yakın sözdiziminden kanıt ara."""
from experiments.p485_baglam_kaniti.bag import paths, parse, tags, lower, result, defer, nominal, window
from experiments.p469_madan_zaman_kosul.bag import predicate_keys

FORMS={"vardı","varsa","varmıştı"}
EXIST="varlık"
ARRIVE="hareket"
STOP={"ama","ve","veya","fakat","çünkü","ki","ile","gibi","göre","için","rağmen"}
TIME={"çoktan","sonunda","henüz","yeni","nihayet","geç","erken","dün"}


def target(w):
    return lower(w["raw"]) in FORMS


def split(keys):
    copulas=[]
    verbs=[]
    for k in keys:
        root,pos,_,end=parse(k)
        if root!="var" or end!="VERB":
            continue
        ts=tags(k)
        if pos in {"NOUN","ADJ"} and ts in (("COP_PAST","AGR_3_SING"),("COP_COND","AGR_3_SING")):
            copulas.append(k)
        if pos=="VERB" and ts in (("TAM_PAST","AGR_3_SING"),("TAM_COND","AGR_3_SING"),
                                  ("TAM_EVID","COP_PAST","AGR_3_SING")):
            verbs.append(k)
    return copulas,verbs


def case(w,label):
    return any(tags(k)[-1:]==(label,) for k in nominal(paths(w)))


def noun(w):
    return any(parse(k)[1]=="NOUN" and parse(k)[3]=="NOUN" and
               all(t=="NUMBER_PL" or t.startswith("POSS_") for t in tags(k)) for k in paths(w))


def modifier(w):
    return any(parse(k)[3] in {"ADJ","NUM","DET"} for k in paths(w))


def left_window(seq,i):
    for w in window(seq,i,-1,5):
        if lower(w["raw"]) in STOP or predicate_keys(w) and not (nominal(paths(w)) or modifier(w)):
            break
        yield w


def choose(keys,left):
    copulas,verbs=split(keys)
    if not copulas and not verbs:
        return defer("doğrudan yüklem adayı yok")
    if not left:
        return defer("sol bağlam yok")
    head=left[0]
    words=[lower(w["raw"]) for w in left]
    dative=case(head,"CASE_DAT")
    # Yönelme, başın hemen önünde veya tek zaman belirtecinin solunda aranır.
    if (len(left)>1 and words[0] in TIME and case(left[1],"CASE_DAT") and
            any(parse(k)[3] in {"ADV","ADJ"} for k in paths(head))):
        dative=True
    exists=[]
    if noun(head):
        if len(left)>1 and words[1]=="bir":
            exists.append("bir ve ad")
        if len(left)>2 and words[2]=="bir" and (modifier(left[1]) or
                (noun(left[1]) and case(head,"POSS_3_SING"))):
            exists.append("bir ile kurulan öbek")
        if case(head,"POSS_3_SING") and len(left)>1 and case(left[1],"CASE_GEN"):
            exists.append("ilgi ve iyelik")
        for j in range(1,len(left)):
            if case(left[j],"CASE_LOC") and all(modifier(z) or case(z,"CASE_ABL")
                    for z in left[1:j]):
                exists.append("bulunma öbeği ve ad")
                break
    if words[0]=="ne" and len(left)>1 and case(left[1],"CASE_LOC"):
        exists.append("bulunma öbeği ve soru sözcüğü")
    if dative and (exists or noun(head) and words[0] not in TIME):
        return defer("yönelme ve ad okuması yarışıyor")
    if dative:
        return result(ARRIVE,"yönelme ile varmak",verbs) if verbs else defer("hareket yolu yok")
    if exists:
        return result(EXIST," / ".join(exists),copulas) if copulas else defer("varlık yolu yok")
    return defer("iyelik, çoğul veya belirtme tek başına yetmez")


def surface_source(w):
    # Sadece tam taranmış, adaysız, kesmeli bir yazımdaki görünür eki kaydet.
    if not w["word"] or not w["complete"] or w["keys"]:
        return False
    stem,sep,end=w["raw"].replace("’","'").rpartition("'")
    parts=stem.split("'")
    return bool(sep and stem[:1].isupper() and all(z.isalpha() for z in parts)
                and lower(end) in {"dan","den","tan","ten"})


def surface(seq,i,strict,left):
    # Yalnız tanı amaçlı. Başka adaysız sözcük veya öbek sınırı aşılmaz.
    if strict["paths"] or len(left)!=2 or i<4:
        return strict
    loc,source,part,head=seq[i-4:i]
    if (any(w["group"]!=seq[i]["group"] for w in (loc,source)) or not surface_source(source)
            or not case(loc,"CASE_LOC") or not noun(head) or case(head,"CASE_DAT")
            or not any(parse(k)[3]=="ADJ" and "VOICE_PASS" in tags(k) and
                       any(t.startswith("PART_") for t in tags(k)) for k in paths(part))):
        return strict
    copulas,_=split(paths(seq[i]))
    return result(EXIST,"bulunma, kesmeli ayrılma yazımı, edilgen sıfat-fiil ve ad",copulas) if copulas else strict


def evaluate(seq,i):
    w=seq[i]
    if not target(w):
        return None
    keys=paths(w)
    left=list(left_window(seq,i))
    strict=choose(keys,left)
    full=surface(seq,i,strict,left)
    return dict(near=choose(keys,left[:2]),strict=strict,full=full,extended=full!=strict,
                context=[u["raw"] for u in (seq[i-4:i] if full!=strict else reversed(left))])
