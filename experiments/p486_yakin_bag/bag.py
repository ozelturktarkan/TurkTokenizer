"""Öneri için yalnız sözcükleri, grup sınırlarını ve P21 anahtarlarını kullan."""
from experiments.p485_baglam_kaniti.bag import (
    classify, paths, parse, tags, nominal, window, lower, result, defer,
    MOTION, OBJECT, TEMPORAL,
)
from experiments.p469_madan_zaman_kosul.bag import source_keys, predicate_keys

MODES=("base","safe","both")
OPT=("TAM_OPT","AGR_1_SING")
ABL=("VN_MA","CASE_ABL")
KEN=(("TAM_AOR","CONV_KEN"),("TAM_AOR","COP_WHILE"))
LINKS={"ve","veya","ile"}
DETS={"bu","şu","bir","her","benim"}


def direct(keys,types):
    return any(not tags(k) and parse(k)[1] in types for k in keys)


def ends(keys,t):
    return any(tags(k)[-1:]==(t,) for k in keys)


def verb_keys(keys,patterns):
    return [k for k in keys if parse(k)[1]=="VERB" and tags(k)[-2:] in patterns]


def punct(seq,i,d,symbols):
    j=i+d
    return (0<=j<len(seq) and seq[j]["group"]==seq[i]["group"]
            and not seq[j]["word"] and seq[j]["raw"] in symbols)


def after_mark(seq,i,d,symbols,limit):
    if not punct(seq,i,d,symbols):
        return []
    return list(window(seq,i+d,d,limit))


def guard(seq,i,keys,left,right,old):
    # Yakın yönetici, daha uzaktaki olumsuz yüklemden önce sınanır.
    abl=[k for k in keys if tags(k)[-2:]==ABL and parse(k)[3]=="NOUN"]
    conv=any(tags(k)[-1:]==("CONV_MADAN",) for k in keys)
    if (abl or conv) and right and source_keys(seq,i):
        if abl:
            return result("eylem adı + ayrılma","bitişik ayrılma isteyen fiil veya gelecek sıfat-fiili ve yönelme",abl)
        return defer("ayrılma isteyen fiil var ama eylem adı adayı yok")
    if old["kind"]=="istek" and direct(keys,{"NOUN","PROPN"}) and len(right)>=3:
        if (lower(right[0]["raw"]) in LINKS and direct(paths(right[1]),{"NOUN","PROPN"})
                and ends(nominal(paths(right[2])),"CASE_INS")):
            return defer("araç bildiren eşgüdümlü ad öbeği")
    if (old["kind"]=="ad veya sıfat + ken" and left and right and direct(keys,{"ADV"})
            and lower(left[0]["raw"]) in {"çok","daha","en","pek","oldukça","fazla"}
            and ends(nominal(paths(right[0])),"CASE_LOC")):
        return defer("derece belirteci, yalın zarf adayı ve bulunma hâlindeki ad")
    return old


def verbal_chain(seq,i,verbs,left,right):
    lk=paths(left[0]) if left else ()
    prev=lower(left[0]["raw"]) if left else ""
    if prev in DETS:
        return None
    nouns=nominal(lk)
    cases={tags(k)[-1] for k in nouns if tags(k)}
    # Tek virgülü yalnız hedefe bitişikse geç. Sağda ikinci bir durak aşılmaz.
    tail=right or after_mark(seq,i,1,{","},12)
    pred=any(predicate_keys(w) for w in tail)
    acc=any(ends(nominal(paths(w)),"CASE_ACC") for w in left[1:4])
    last=after_mark(seq,i,-1,{","},1)
    coordinated=(prev in LINKS and len(left)>1 and predicate_keys(left[1]))
    preceding=(last and predicate_keys(last[0])) or coordinated
    following=bool(right and verb_keys(paths(right[0]),KEN))
    adj=any(parse(k)[3]=="ADJ" for k in lk)
    selected=[]
    for k in verbs:
        root=parse(k)[0]
        reason=None
        if root not in MOTION|OBJECT:
            continue
        if any(ends(lk,t) for t in ("CONV_IP","CONV_ARAK")):
            reason="önceki zarf-fiille eylem zinciri"
        elif prev=="diye" and root in {"düşün","söyle","sor","anlat"}:
            reason="aktarım ilgeci ve düşünce veya söz fiili"
        elif prev=="karşı" and root=="çık" and len(left)>1 and ends(nominal(paths(left[1])),"CASE_DAT"):
            reason="yönelme ve karşı ilgeci"
        elif root in OBJECT and "CASE_INS" in cases:
            reason="araç bildiren tümleç"
        elif root in OBJECT and acc and (cases & {"CASE_ABL","CASE_DAT"} or adj):
            reason="belirtili nesne ile yön, kaynak veya nitelik"
        elif root in MOTION and left and any(parse(h)[0] in {"de","söyle","anlat"}
                                               for h in predicate_keys(left[0])) and punct(seq,i,1,{".","!","?"}):
            reason="solda aktarım yüklemi ve cümle sonu"
        elif preceding and pred:
            reason="iki çekimli yüklem arasında eylem"
        elif following and nouns:
            reason="ad ve art arda iki eylem"
        elif pred and (direct(lk,{"NOUN","PROPN","PRON"}) or
                       any(t.startswith(("NUMBER_","POSS_")) for t in cases)):
            reason="yalın veya çekimli ad ve yakın yüklem"
        elif i==0 and pred and any(ends(nominal(paths(w)),"CASE_ACC") for w in tail):
            reason="cümle başı, nesne ve yakın yüklem"
        if reason:
            selected.append((k,reason))
    if selected:
        return result("geniş zaman + ken"," / ".join(sorted({v for _,v in selected})),[k for k,_ in selected])
    return None


def adverbial(seq,i,conv,left,right):
    prev=lower(left[0]["raw"]) if left else ""
    if prev in DETS or (right and lower(right[0]["raw"]) in TEMPORAL|{"sonra","dolayı","ötürü","itibaren"}):
        return None
    lk=paths(left[0]) if left else ()
    if prev in LINKS and len(left)>1 and predicate_keys(left[1]) and right and predicate_keys(right[0]):
        return result("zarf-fiil","bağlaçla sıralanan iki yüklem",conv)
    if (direct(lk,{"NOUN"}) and len(right)>=2 and ends(nominal(paths(right[0])),"CASE_ACC")
            and predicate_keys(right[1])):
        return result("zarf-fiil","yalın ad, ayrı belirtili nesne ve bitişik yüklem",conv)
    if prev in {"hiç","şey"} or ends(nominal(lk),"CASE_ACC"):
        tail=after_mark(seq,i,1,{",","-","–","—"},6)
        if any(predicate_keys(w) for w in tail) and any(ends(nominal(paths(w)),"CASE_ACC") for w in tail):
            return result("zarf-fiil","sol tümleç ve tek durak sonrası nesneli yargı",conv)
    return None


def optative(seq,i,wish,left,right):
    prev=lower(left[0]["raw"]) if left else ""
    if prev in DETS:
        return None
    lk=paths(left[0]) if left else ()
    if (prev in {"ne","nasıl","niye","neden","nereye"} and right and direct(paths(right[0]),{"NOUN","PROPN"})
            and punct(seq,i,2,{"?"})):
        return result("istek","soru sözü ve seslenme",wish)
    if any(verb_keys(paths(w),{OPT}) for d in (-1,1) for w in after_mark(seq,i,d,{","},1)):
        return result("istek","virgülle sıralı istekler",wish)
    if direct(lk,{"NOUN"}) and len(left)==1 and punct(seq,i,-2,{","}):
        if any(direct(paths(w),{"NOUN"}) for w in after_mark(seq,i-1,-1,{","},1)):
            return result("istek","virgülle sıralanmış yalın adlar",wish)
    selected=[k for k in wish if (parse(k)[0]=="ol" and direct(lk,{"ADJ"})) or
              (parse(k)[0] in {"kal","ol"} and prev=="zorunda" and len(left)>1 and
               any(any(t.startswith("INF_") or t=="VN_MAK" for t in tags(h)) for h in paths(left[1])))]
    if selected:
        return result("istek","sıfat veya zorunluluk öbeği ve yardımcı fiil",selected)
    return None


def evaluate(seq,i):
    old=classify(seq,i,"both")
    keys=paths(seq[i])
    left=list(window(seq,i,-1,4))
    right=list(window(seq,i,1,12))
    safe=guard(seq,i,keys,left,right,old)
    change=None
    # Yalnız eski ertelemeyi genişlet. Koruma ile geri çekilen öneriyi yeniden açma.
    if safe is old and not old["paths"]:
        verbs=verb_keys(keys,KEN)
        conv=[k for k in keys if parse(k)[1]=="VERB" and tags(k)[-1:]==("CONV_MADAN",)]
        wish=verb_keys(keys,{OPT})
        if verbs:
            change=verbal_chain(seq,i,verbs,left,right)
        elif conv:
            change=adverbial(seq,i,conv,left,right)
        elif wish:
            change=optative(seq,i,wish,left,right)
    return dict(base=old,safe=safe,both=change or safe)
