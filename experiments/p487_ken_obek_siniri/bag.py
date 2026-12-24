"""Yerel öbekler ve sınırlı eylem zincirleri. Bağlam dışı yollara erişmez."""
from experiments.p486_yakin_bag.bag import (
    evaluate as previous, direct, ends, verb_keys, after_mark, punct, KEN, DETS, LINKS,
)
from experiments.p485_baglam_kaniti.bag import (
    paths, parse, tags, nominal, window, lower, result, defer, MOTION, OBJECT,
)
from experiments.p469_madan_zaman_kosul.bag import predicate_keys

MODES=("base","safe","both")
CONV=("CONV_IP","CONV_ARAK")
DEGREE={"çok","daha","en","pek","oldukça","fazla"}


def word(w):
    return lower(w["raw"])


def case(w,tag):
    return ends(nominal(paths(w)),tag)


def inflected(w,tag):
    return any(tag in tags(k) for k in paths(w))


def coordinated(seq,i,left):
    # Her iki eylemin ayrı nesnesi ve ikinci eylemin olumsuz belirteci olmalı.
    tail=after_mark(seq,i,1,{","},6)
    if not left or not case(left[0],"CASE_ACC"):
        return False
    for j in range(2,len(tail)):
        if (word(tail[j-1])=="hiç" and case(tail[j-2],"CASE_ACC")
                and ends(paths(tail[j]),"CONV_MADAN") and punct(seq,i,j+3,{","})):
            return True
    return False


def guard(seq,i,left,old):
    if old["reason"]=="belirtili nesne ile yön, kaynak veya nitelik":
        # Sıfatın kendi belirtme adayı, aradaki belirleyiciyi aşamaz.
        for unit in left[1:]:
            if word(unit) in DETS:
                bare=direct(paths(left[0]),{"NOUN"})
                if bare and word(unit)=="bir" and punct(seq,i,1,{":"}) and punct(seq,i,2,{"-","–","—"}):
                    return result(old["kind"],"bir ile kurulan yalın nesne ve konuşma başlangıcı",old["paths"])
                return defer("belirleyici ötesindeki belirtme adayı")
            if case(unit,"CASE_ACC"):
                break
    if old["reason"]=="sol tümleç ve tek durak sonrası nesneli yargı":
        tail=after_mark(seq,i,1,{",","-","–","—"},6)
        # “anlamış olabileceğinizi” içindeki çekim bir ana yüklem kanıtı sayılmaz.
        def embedded(j):
            return j+1<len(tail) and any(parse(k)[0]=="ol" and any(
                t.startswith(("PART_","VN_","INF_")) for t in tags(k)) for k in paths(tail[j+1]))
        if not any(predicate_keys(w) and not embedded(j) for j,w in enumerate(tail)):
            if coordinated(seq,i,left):
                return result(old["kind"],"ayrı nesneler ve art arda iki olumsuz zarf-fiil",old["paths"])
            return defer("çekim adayı yan cümlenin içinde")
    return old


def evidence(seq,i,root,left,right,tail):
    prev=word(left[0]) if left else ""
    if root not in MOTION|OBJECT or prev in DETS|DEGREE:
        return None
    if (len(left)>1 and prev in LINKS and predicate_keys(left[1])
            and punct(seq,i,1,{":"}) and punct(seq,i,2,{"-","–","—"})):
        return "çekimli fiil, bağlaç ve doğrudan konuşma başlangıcı"
    if root in MOTION:
        if (len(left)>=2 and case(left[1],"CASE_ABL") and
                (direct(paths(left[0]),{"NOUN"}) or case(left[0],"NUMBER_PL"))):
            return "ayrılma öbeği, yalın veya çoğul özne ve hareket"
        if (len(left)>=2 and direct(paths(left[0]),{"NOUN"}) and inflected(left[1],"PART_DIK")
                and len(right)>=3 and direct(paths(right[0]),{"PRON"}) and word(right[1]) in {"de","da"}
                and any(ends(paths(w),t) for t in CONV for w in right[2:6])):
            return "sıfat-fiilli özne ve yeni özneyle süren eylem zinciri"
        if i==0 and right and word(right[0]) in {"kimse","hiçbiri"}:
            for j in range(2,len(right)):
                if (word(right[j])=="rağmen" and any(
                        parse(k)[0]=="ol" and "VN_MA" in tags(k) and tags(k)[-1:]==("CASE_DAT",)
                        for k in paths(right[j-1])) and inflected(right[j-2],"POLARITY_NEG")):
                    return "cümle başında olumsuz özne ve rağmen öbeği"
        if (left and prev not in LINKS and len(tail)>=4 and word(tail[1]) in {"da","de"}
                and nominal(paths(tail[0])) and case(tail[2],"CASE_LOC")
                and any(parse(k)[0]==root and "TAM_AOR" in tags(k) for k in predicate_keys(tail[3]))):
            return "ikinci özne, yer ve aynı kökte geniş zaman"
    if root in OBJECT and len(left)>=2:
        if (case(left[0],"CASE_DAT") and case(left[1],"NUMBER_PL") and tail
                and any(predicate_keys(w) for w in tail)):
            return "çoğul ad, yönelme ve virgülden sonra yargı"
        if (direct(paths(left[0]),{"NOUN"}) and case(left[1],"CASE_LOC") and
                any(t.startswith("POSS_") for k in nominal(paths(left[1])) if ends([k],"CASE_LOC")
                    for t in tags(k)) and tail and len(tail)>1 and case(tail[1],"CASE_GEN")):
            return "iyelikli yer öbeği, yalın nesne ve yeni tamlayan"
    return None


def extend(seq,i,keys,left):
    conv=[k for k in keys if parse(k)[1]=="VERB" and tags(k)[-1:]==("CONV_MADAN",)]
    if (conv and len(left)==2 and word(left[1])=="hiçbir" and word(left[0])=="şey"
            and direct(paths(left[0]),{"NOUN","PRON"}) and punct(seq,i,-3,{","}) and punct(seq,i,1,{","})):
        return result("zarf-fiil","iki virgül arasında olumsuz belgisiz nesne ve zarf-fiil",conv)
    verbs=verb_keys(keys,KEN)
    if not verbs:
        return None
    right=list(window(seq,i,1,8))
    tail=after_mark(seq,i,1,{","},8)
    good=[]
    for k in verbs:
        why=evidence(seq,i,parse(k)[0],left,right,tail)
        if why:
            good.append((k,why))
    if good:
        return result("geniş zaman + ken"," / ".join(sorted({x for _,x in good})),[k for k,_ in good])
    if i>0 and not left:
        near=seq[i-1]
        if near["group"]!=seq[i]["group"]:
            return defer("sol birim grup sınırında veya korunmuş aralıkta")
        if near["word"] and not paths(near):
            return defer("sol sözcüğün tamamlanmış adayı yok")
    if punct(seq,i,1,{";",":"}):
        return defer("konuşma sınırında bağımsız eylem kanıtı yok")
    return None


def evaluate(seq,i):
    old=previous(seq,i)["both"]
    left=list(window(seq,i,-1,4))
    safe=guard(seq,i,left,old)
    additional=None
    if safe is old and not old["paths"] and paths(seq[i]):
        additional=extend(seq,i,paths(seq[i]),left)
    return dict(base=old,safe=safe,both=additional or safe)
