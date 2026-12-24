"""Sözcük türü ve çatı kanıtını, görev ve temsil uyarılarından ayrı tut."""
import re
from experiments.p480_coklu_yol_kaniti.bag import parse, tags, nearby, filtered
from experiments.p468_zaman_eylem_zinciri.bag import OBJECT, lower
from experiments.p470_kosul_birlesik_yuklem.bag import DATIVE, PERSON
from experiments.p481_cati_ve_ad_rakibi.bag import has_case


def nominal_root(branch,old):
    if branch not in ("K09.2","K12.2") or len(old)<2:
        return None
    need = ("COP_WHILE",) if branch=="K12.2" else ("COP_PRESENT","AGR_1_SING")
    readings = {parse(k) for k in old if tags(k)==need}
    pairs = {r for r,p,t,e in readings if p=="NOUN" and (r,"ADJ",t,e) in readings}
    if len(pairs)==1:
        return next(iter(pairs))


def preferred_kind(proof):
    for kind,other in (("NOUN","ADJ"),("ADJ","NOUN")):
        if len(set(proof.get(kind,())))>=2 and not proof.get(other):
            return kind


def nominal(seq,i,branch,old,proof):
    root = nominal_root(branch,old)
    if not root:
        return old,""
    if branch=="K09.2":
        if not nearby(seq,i,i-1) or PERSON.get(lower(seq[i-1]["raw"]))!="1_SING" or not any(
                parse(k)[1:]==("PRON",(),"PRON") for k in seq[i-1]["keys"]):
            return old,"birinci kişi öznesi eksik"
    kind = preferred_kind(proof)
    if not kind:
        return old,"dış belge tanıkları yetersiz veya çatışıyor"
    def keep(k):
        r,p,_,_ = parse(k)
        if r==root and p in ("NOUN","ADJ"):
            return p==kind
        # Yönelme eki bağımsız bir belirsizlik. Tür kanıtı tek başına onu elemez.
        return True
    return filtered(old,keep),"başka belgelerde tamlama" if kind=="NOUN" else "başka belgelerde derece veya bir öncesi niteleme"


def stem_pair(old,voice):
    if len(old)!=2:
        return None
    for a,b in (old,old[::-1]):
        x,p,t,end = parse(a)
        y,q,u,other = parse(b)
        suffixes = ("n","ın","in","un","ün","ıl","il","ul","ül") if voice=="VOICE_PASS" else ("t","tır","tir","tur","tür","dır","dir","dur","dür")
        if (p==q=="VERB" and end==other and tags(a)[:1]==(voice,) and t[1:]==u and
                y.startswith(x) and y[len(x):] in suffixes):
            return a,b


def source_mark(seq,i):
    left = nearby(seq,i,i-1)
    if has_case(left,"CASE_ABL"):
        return "ayrılma adayı"
    if left or i<1:
        return ""
    prev = seq[i-1]
    # Yalnız yüzey tanığı. Önceki sözcük için çözümleme icat edilmez.
    if (prev["complete"] and prev["word"] and prev["group"]==seq[i]["group"] and
            re.fullmatch(r"[^\W\d_]+(?:['’][^\W\d_]+)*['’][dt][ae]n",lower(prev["raw"]))):
        return "kesme sonrası ayrılma biçimi"
    return ""


def report_command(seq,i,old):
    if len(old)!=2 or len({parse(k)[:2] for k in old})!=1:
        return []
    imp = [k for k in old if tags(k)==("POLARITY_NEG","TAM_IMP","AGR_2_SING") and parse(k)[3]=="VERB"]
    if not imp or not any(tags(k)==("VN_MA",) and parse(k)[3]=="NOUN" for k in old):
        return []
    if not has_case(nearby(seq,i,i-2),"CASE_ACC") or not any(
            parse(k)[0] in DATIVE and tags(k)[-1:]==("CASE_DAT",) for k in nearby(seq,i,i-1)):
        return []
    if not any(parse(k)[1:]==("PROPN",(),"PROPN") for k in nearby(seq,i,i+1)):
        return []
    if i+3>=len(seq) or seq[i+2]["raw"] not in {'"','”','»'} or seq[i+2]["group"]!=seq[i]["group"]:
        return []
    if any(parse(k)[0] in {"de","söyle","sor","bağır","seslen","fısılda"} and parse(k)[3]=="VERB"
           and "TAM_PAST" in tags(k) for k in nearby(seq,i,i+3)):
        return imp
    return []


def order_pair(old):
    if len(old)!=2:
        return False
    x,y = sorted((parse(k) for k in old),key=lambda a:a[2])
    r,p,t,e=x
    s,q,u,f=y
    return (r==s and p==q==e==f=="VERB" and len(t)==len(u) and len(t)>=3 and
            t[:-2]==u[:-2] and t[-3][0]=="TAM_FUT" and t[-2:]==u[-2:][::-1] and
            {z[0] for z in t[-2:]}=={"AGR_3_SING","COP_GENERAL"})


def evaluate(seq,i,branch,old,proof,risk):
    if not set(old)<=set(seq[i]["keys"]):
        raise ValueError("P21 dışı yol")
    reasons = []
    shape = full = old
    note,case,proposal = "","",[]
    if risk:
        case,note,proposal = "görev",risk["reason"],risk["alternatives"]
        if not proposal or set(proposal)&set(old) or not set(proposal)<=set(seq[i]["keys"]):
            raise ValueError("Rakip yol")
    elif branch and len(old)>1 and nearby(seq,i,i):
        left,right = nearby(seq,i,i-1),nearby(seq,i,i+1)
        passive = stem_pair(old,"VOICE_PASS")
        if nominal_root(branch,old):
            case = "kök türü"
            full,note = nominal(seq,i,branch,old,proof)
        elif branch=="K16.4" and passive and tags(passive[0])==("VOICE_PASS","PART_MIS"):
            case = "çatı"
            cue = source_mark(seq,i)
            if cue and parse(passive[0])[0] in OBJECT and any(parse(k)[1]==parse(k)[3]=="NOUN" and
                    tags(k) in ((),("NUMBER_PL",)) for k in right):
                shape = full = [passive[0]]
                note = cue+" ve izleyen ad başı"
            else:
                note = "kaynak veya ad başı yetersiz"
        elif branch=="K13.1" and stem_pair(old,"VOICE_CAUS"):
            case = "çatı"
            note = "ettirgenlik ve gövde ayrımı açık"
            if (right and lower(seq[i+1]["raw"])=="önce" and has_case(left,"CASE_ACC") and
                    all(tags(k)[-2:]==("VN_MA","CASE_ABL") for k in old)):
                note = "belirtili nesne ve önce iki geçişli yolu da destekliyor"
        elif branch=="K13.4" and passive:
            case = "çatı"
            note = "edilgen ve sözlüksel fiil ayrımı açık"
            if (i>=2 and seq[i-2]["group"]==seq[i]["group"] and seq[i-2]["raw"].isdigit() and
                    any(parse(k)[1:]==("NOUN",(),"NOUN") for k in left)):
                note = "sayı ve yalın ad iki okumayla da bağdaşabilir"
        elif branch=="K10.2":
            proposal = report_command(seq,i,old)
            case = "emir"
            note = "nesne, yönelme, hitap ve aktarım" if proposal else "emir kanıtı eksik"
        elif branch=="K16.1" and order_pair(old):
            case,note = "ek sırası","aynı gelecek zaman, üçüncü tekil ve bildirme, iki farklı P21 yolu"
    if full!=old:
        reasons.append(note)
    return dict(old=old,shape=shape,full=full,reasons=reasons,case=case,note=note,proof=proof,
                proposal=proposal,applied=False)
