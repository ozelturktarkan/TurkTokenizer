"""Bağlamı, yüklemin yollarını ve kanıtın kapsamını birbirinden ayır."""
from experiments.p491_varlik_baglari.bag import (
    span, word, target, split, paths, parse, tags, case, noun, bare_name, possessors,
    modifier, final, predicate_keys, result, defer, ARRIVE, EXIST, TIME,
)

DAT="yönelme"
PHRASE="öbek"
INTERRUPT="ara yapı"
CHECK="dayanak"
RULES=(DAT,PHRASE,INTERRUPT,CHECK)


def has_chain(u,*suffix,origin=None,end=None):
    return any((origin is None or parse(k)[1]==origin) and (end is None or parse(k)[3]==end)
               and tags(k)[-len(suffix):]==suffix for k in paths(u))


def overt_noun(u):
    return any(parse(k)[1]==parse(k)[3]=="NOUN" and all(
        t=="NUMBER_PL" or t.startswith("POSS_") for t in tags(k)) for k in paths(u))


def clean_part(u):
    for k in paths(u):
        if parse(k)[1]!="VERB" or parse(k)[3] not in {"NOUN","ADJ"}:
            continue
        ts=tags(k)
        if "PART_AN" in ts and ts[ts.index("PART_AN")+1:] in ((),("ZERO_NOUN",),("NUMBER_PL",),
                                                             ("ZERO_NOUN","NUMBER_PL")):
            return True
    return False


def grounding(left,conditional):
    """Sıfatın derecesini miktardan, düz adın iyeliğini rakip sıfat-fiilden ayır."""
    if not left:
        return "",[]
    h=left[0]
    cautions=[]
    if (len(left)>=4 and word(left[1])=="bir" and final(left[2],"ADJ") and
            word(left[3]) in {"çok","pek","az","daha","en"} and noun(h)):
        cautions.append("derece sözcüğü sıfatı niteliyor")
        return "bir ile kurulan ad öbeği",cautions
    if not conditional:
        return "",cautions
    competing=any(parse(k)[1]=="VERB" and any(t.startswith("PART_") for t in tags(k))
                  for k in paths(h))
    if competing and overt_noun(h) and possessors(h) and len(left)>1 and noun(left[1]):
        cautions.append("yalın ad kökünde iyelik var, rakip türetim sıfat-fiil kanıtı sayılmadı")
        if len(left)>2 and case(left[2],"CASE_LOC"):
            return "bulunma öbeğinde iyelikli ad tamlaması",cautions
        return "",cautions
    if clean_part(h) and (has_chain(h,"NUMBER_PL") or any(
            case(v,"CASE_ACC") or possessors(v) for v in left[1:3])):
        return "doğrudan sıfat-fiil ve koşul",cautions
    return "",cautions


def attached(left,right,conditional):
    """Tek bir yönelmeyi açıklayan iç yapıyı ara. Başka yönelme varsa gevşetme."""
    datives=[j for j,v in enumerate(left) if case(v,"CASE_DAT")]
    if len(datives)!=1:
        return ""
    j=datives[0]
    h=left[0]
    if (j==0 and len(left)>=3 and bare_name(h) and word(left[1])=="bir"
            and case(left[2],"CASE_LOC")):
        return "bulunma ve bir sonrasında yalın özel ad"
    if (j>=2 and conditional and word(h) in {"kim","kimler"} and final(h,"PRON") and
            has_chain(left[j],"VN_MA","CASE_DAT",origin="VERB") and
            j+1<len(left) and case(left[j+1],"CASE_ACC") and case(left[j-1],"CASE_ABL")
            and right and predicate_keys(right[0])):
        return "nesneli amaç öbeği ve ardından kim koşulu"
    if (j in (3,4) and word(left[1])=="ne" and possessors(h)
            and has_chain(left[2],"VN_MA","CASE_GEN",origin="VERB")
            and all(noun(u) for u in left[3:j])):
        return "yönelme, ilgi ekli eylem adı ve ne ile iyelik"
    if (j>=3 and noun(h) and has_chain(left[j-1],"VN_MA","POSS_3_SING",origin="VERB")
            and has_chain(left[j-2],"POSS_3_SING","CASE_LOC")
            and all(word(v) in {"da","de","yalnız","sadece"} for v in left[1:j-2])):
        return "yönelme ve eylem adı bulunma öbeğinin içinde"
    return ""


def continuous(left):
    if len(left)>=2 and has_chain(left[1],"CONV_IP",origin="VERB") and any(
            has_chain(left[0],"PART_MIS",t,"POSS_3_SING",origin="VERB",end="NOUN")
            for t in ("A_NESS","N_NESS_PLACE")):
        return "zarf-fiil ve iyelikli deneyim adı"
    return ""


def coordinated(prefix):
    # Bulunma + niteleyici öbek + ad + ve + ... -ki + ad
    if len(prefix)<6 or not noun(prefix[-1]) or not has_chain(prefix[-2],"CASE_LOC","REL_KI_ADJ"):
        return ""
    for j in range(len(prefix)-3,max(0,len(prefix)-6),-1):
        if word(prefix[j])!="ve" or not final(prefix[j],"CONJ") or not noun(prefix[j-1]):
            continue
        if not all(noun(v) or modifier(v) for v in prefix[j+1:-2]):
            continue
        for n in range(j-2,-1,-1):
            if (has_chain(prefix[n],"POSS_3_SING","CASE_LOC")
                    and all(modifier(v) for v in prefix[n+1:j-1])
                    and not any(case(v,"CASE_DAT") for v in prefix[n:])):
                return "bulunma sonrasında ve ile sıralı iki ad öbeği"
    return ""


def interrupted(prefix):
    """Alıntı içini dış yüklemin yönelme denetimine katma."""
    if len(prefix)<5:
        return ""
    marks={'"':'"','”':'“','»':'«'}
    end=prefix[-1]["raw"]
    if end in marks and prefix[-2]["raw"]=="?":
        for j in range(len(prefix)-4,1,-1):
            if prefix[j]["raw"]!=marks[end]:
                continue
            body=prefix[j+1:-2]
            if (case(prefix[j-2],"CASE_GEN") and has_chain(prefix[j-1],"POSS_3_SING","CASE_LOC")
                    and all(paths(v) for v in body) and any(has_chain(v,"PART_DIK","POSS_3_SING")
                    for v in body)):
                return "ilgi ve bulunma sonrasında kapalı soru alıntısı"
            break
    if (end=="," and word(prefix[-2]) in {"da","de"} and
            has_chain(prefix[-3],"POLARITY_NEG","TAM_COND","COP_PAST","AGR_3_SING",origin="VERB")):
        for j in range(1,len(prefix)-4):
            if not possessors(prefix[j]):
                continue
            tail=prefix[j+1:-3]
            if not tail or not all(noun(u) or bare_name(u) or modifier(u) or word(u).isdecimal() for u in tail):
                continue
            for k in range(max(0,j-5),j):
                if (case(prefix[k],"CASE_GEN") and all(modifier(u) or noun(u) for u in prefix[k+1:j])
                        and not any(case(u,"CASE_DAT") for u in prefix[k:-3])):
                    return "iyelikli öbekten sonra olumsuz koşul, ekleme ve virgül"
    return ""


def diagnostic(seq,i,left):
    """Yazım ipuçları karar üretemez."""
    if i>=2:
        a,b=seq[i-2:i]
        if b["raw"] in {"'","’"} and not paths(a) and "'" in a["raw"].replace("’","'"):
            return "birleşmiş yazım ve kapanış işareti"
        if a["group"] is None and possessors(b):
            return "iyelikten önce hizasız birim"
        if case(a,"CASE_LOC") and b["word"] and b["complete"] and not paths(b):
            return "bulunmadan sonra adaysız sözcük"
    if i>=3 and possessors(seq[i-1]) and all(
            u["word"] and u["complete"] and not paths(u) for u in seq[i-3:i-1]):
        return "iyelikten önce iki adaysız sözcük"
    if len(left)>=2 and [word(u) for u in left[:2]]==["zaman","her"]:
        return "sıklık hem varlığa hem harekete uyabilir"
    return ""


def evaluate(seq,i):
    u=seq[i]
    roots,verbs=split(paths(u))
    left=list(span(seq,i,-1))
    right=list(span(seq,i,1))
    prefix=[]
    for v in reversed(seq[max(0,i-15):i]):
        if v["group"] is None or v["group"]!=u["group"]:
            break
        prefix.append(v)
    prefix.reverse()
    evidence={}
    warnings=[]
    def finish(decision,blocked=False):
        return dict(decision=decision,evidence=evidence,blocked=blocked,warnings=warnings,
                    diagnostic=diagnostic(seq,i,left),left=[v["raw"] for v in reversed(left)])
    if not target(u) or not (roots or verbs):
        return finish(defer("hedef veya tam yol yok"))
    conditional=word(u)=="varsa"
    local,warnings=grounding(left,conditional)
    for name,reason in ((CHECK,local),(DAT,attached(left,right,conditional)),
                        (PHRASE,continuous(left) or coordinated(prefix)),(INTERRUPT,interrupted(prefix))):
        if reason:
            evidence[name]=reason
    if left and DAT not in evidence:
        immediate=case(left[0],"CASE_DAT")
        delayed=(len(left)>1 and word(left[0]) in TIME and final(left[0],"ADJ","ADV")
                 and case(left[1],"CASE_DAT"))
        if immediate or delayed:
            if evidence or (immediate and (noun(left[0]) or bare_name(left[0]) or possessors(left[0]))):
                return finish(defer("yönelme ile ad okuması yarışıyor"),True)
            return finish(result(ARRIVE,"doğrudan yönelme",verbs) if verbs else defer("hareket yolu yok"))
        if any(case(v,"CASE_DAT") for v in left[1:]):
            return finish(defer("yönelmenin iç yapıya ait olduğu doğrulanamadı"),True)
    if evidence and roots:
        return finish(result(EXIST," / ".join(evidence.values()),roots))
    return finish(defer(diagnostic(seq,i,left) or "yeterli yapı desteği yok"))
