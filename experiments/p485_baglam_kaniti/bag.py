"""Sadece görünen bağlam, ham yazım, sınırlar ve P21 anahtarları."""
from experiments.p480_coklu_yol_kaniti.bag import parse,tags
from experiments.p468_zaman_eylem_zinciri.bag import lower,MOTION,OBJECT

MODES=("left","right","both")
NOM={"NOUN","PROPN","PRON"}
DIRECTION={"ileri","geri","aşağı","yukarı","içeri","dışarı","doğru"}
TEMPORAL={"önce","evvel"}
PURPOSE={"diye","ki","bari","derken"}
QUESTIONS={"mı","mi","mu","mü","?"}
STOP={"ama","fakat","çünkü","ancak","oysa"}


def paths(u):
    return u["keys"] if u["word"] and u["complete"] and u["group"] is not None else ()


def nominal(keys):
    return [k for k in keys if parse(k)[3] in NOM and not any(t.startswith("COP_") for t in tags(k))]


def finite(keys):
    for k in keys:
        ts=tags(k)
        if parse(k)[3]=="VERB" and any(t.startswith("AGR_") for t in ts) and any(
                t.startswith(("TAM_","COP_")) and t not in ("TAM_IMP","COP_PRESENT","COP_WHILE") for t in ts):
            return True
    return False


def window(seq,i,step,limit=12):
    for offset in range(1,limit+1):
        j=i+step*offset
        if not 0<=j<len(seq) or seq[j]["group"]!=seq[i]["group"]:
            break
        u=seq[j]
        w=lower(u["raw"])
        if w in STOP or not u["word"] or not u["complete"] or not paths(u):
            break
        yield u


def result(kind,why,keys):
    return dict(kind=kind,reason=why,paths=list(keys))


def defer(why):
    return result("ertele",why,[])


def classify(seq,i,mode):
    if mode not in MODES:
        raise ValueError("Bağlam yönü")
    u=seq[i]
    keys=paths(u)
    if not keys:
        return defer("aday veya tam arama yok")
    verb=[k for k in keys if parse(k)[1]=="VERB" and tags(k)[-2:] in
          (("TAM_AOR","CONV_KEN"),("TAM_AOR","COP_WHILE"))]
    state=[k for k in keys if parse(k)[1] in NOM|{"ADJ"} and tags(k)[-1:] in
           (("CONV_KEN",),("COP_WHILE",)) and all(t=="NUMBER_PL" or t.startswith(("CASE_","POSS_"))
                                                 for t in tags(k)[:-1])]
    abl=[k for k in keys if parse(k)[1]=="VERB" and tags(k)[-2:]==("VN_MA","CASE_ABL")]
    conv=[k for k in keys if parse(k)[1]=="VERB" and tags(k)[-1:]==("CONV_MADAN",)]
    wish=[k for k in keys if parse(k)[1]=="VERB" and tags(k)[-2:]==("TAM_OPT","AGR_1_SING")]
    if not (verb or state or abl or conv or wish):
        return defer("kapsam dışı")
    left=list(window(seq,i,-1)) if mode!="right" else []
    right=list(window(seq,i,1)) if mode!="left" else []
    prev=lower(left[0]["raw"]) if left else ""
    after=lower(right[0]["raw"]) if right else ""
    question=(mode!="left" and i+1<len(seq) and seq[i+1]["group"]==u["group"] and seq[i+1]["raw"]=="?")
    lk=paths(left[0]) if left else ()
    nouns=nominal(lk)
    cases={tags(k)[-1] for k in nouns if tags(k)}
    bare=any(not tags(k) and parse(k)[1] in NOM for k in nouns)
    pred=any(finite(paths(z)) for z in right)
    if verb or state:
        if state and prev in {"bir","bu","şu","her"}:
            return result("ad veya sıfat + ken","belirleyici",state)
        if state and not verb:
            if pred or any(parse(k)[1]=="NUM" for k in lk) or any(finite(paths(z)) for z in left):
                return result("ad veya sıfat + ken","ad yüklemi ve çevreleyen yargı veya sayı",state)
            return defer("ad yüklemi bağlamı eksik")
        selected=[]
        for k in verb:
            root=parse(k)[0]
            if root in MOTION and (prev in DIRECTION or cases & {"CASE_DAT","CASE_ABL","CASE_LOC","CASE_INS"}):
                selected.append((k,"yön veya yer"))
            elif root in OBJECT and "CASE_ACC" in cases:
                selected.append((k,"belirtili nesne"))
            elif root=="et" and (nouns or any(parse(h)[3]=="ADJ" for h in lk)):
                selected.append((k,"yardımcı eylem öncesi ad veya sıfat"))
            elif pred and bare and root in (MOTION|OBJECT|{"bat","doğ","es","yağ"}):
                selected.append((k,"yalın ad ve izleyen yargı"))
            elif pred and any(parse(h)[3]=="ADV" for h in lk):
                selected.append((k,"belirteç ve izleyen yargı"))
        if selected:
            return result("geniş zaman + ken"," / ".join(sorted({why for _,why in selected})),[k for k,_ in selected])
        if verb and not state and pred:
            return result("geniş zaman + ken","izleyen yargı ve ad rakibi yok",verb)
        return defer("eylem ve ad ayrımı açık")
    if abl or conv:
        if after in TEMPORAL:
            return result("eylem adı + ayrılma","zaman ilgeci",abl) if abl else defer("eylem adı adayı yok")
        if after in {"sonra","dolayı","ötürü","itibaren"}:
            return defer("ayrılma isteyen başka ilgeç")
        if prev in {"bu","şu","bir","her"}:
            return defer("ad öbeği olasılığı")
        if not conv or not right:
            return defer("zarf-fiil için sağ bağlam eksik")
        next_keys=paths(right[0])
        if any(parse(k)[0] in {"dur","et","yap","ol"} and parse(k)[1]=="VERB" and
               set(tags(k)) & {"ABILITY","POLARITY_NEG"} for k in next_keys):
            return result("zarf-fiil","yeterlik veya olumsuzlukla süren eylem",conv)
        if pred and ("CASE_ACC" in cases or prev in {"hiç","şey"} or any(parse(h)[3]=="ADV" for h in lk)):
            return result("zarf-fiil","sol tümleç veya belirteç ve sağ yargı",conv)
        if pred and any("POLARITY_NEG" in tags(k) for z in right for k in paths(z) if finite([k])):
            return result("zarf-fiil","izleyen olumsuz yüklem",conv)
        return defer("zaman ve koşul ayrımı açık")
    if wish:
        if prev in {"bir","bu","şu","her","benim"}:
            return defer("ad yüklemi rakibi")
        if after in PURPOSE:
            return result("istek","amaç veya aktarım",wish)
        if (after in QUESTIONS or question) and prev in {"ne","nasıl","niye","neden","nereye","şimdi"}:
            return result("istek","soru çerçevesi",wish)
        if "CASE_ACC" in cases or (prev=="ben" and len(left)>1 and any(
                tags(k)[-1:]==("CASE_ACC",) for k in nominal(paths(left[1])))):
            return result("istek","belirtili nesne",wish)
        if any("POLARITY_NEG" in tags(k) for k in wish) and (prev=="hiç" or bare):
            return result("istek","olumsuzluk ve sol bağlam",[k for k in wish if "POLARITY_NEG" in tags(k)])
        if any(tags(k)[-2:]==("TAM_OPT","AGR_1_SING") for z in left[:2]+right[:2] for k in paths(z)):
            return result("istek","yakın istek kipi",wish)
        return defer("istek kanıtı eksik")
    return defer("kapsam dışı")


def evaluate(seq,i):
    return {mode:classify(seq,i,mode) for mode in MODES}
