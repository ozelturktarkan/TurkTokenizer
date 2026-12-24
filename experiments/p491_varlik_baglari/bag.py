"""Her konumda aynı dört bağlamı P21 adayları ve ham yazım ile ara."""
from experiments.p490_varlik_hareket.bag import (
    target, split, paths, parse, tags, lower, nominal, result, defer, case, noun, modifier,
    predicate_keys, TIME, ARRIVE, EXIST,
)

LIMITS={"ama","ve","veya","fakat","çünkü","ki","ile","gibi","göre","için","rağmen","ancak","oysa"}
QUANT="nicelik"
POSS="iyelik"
QUERY="soru"
SCOPE="kapsam"
RULES=(QUANT,POSS,QUERY,SCOPE)
CASE={"CASE_ACC","CASE_DAT","CASE_LOC","CASE_ABL","CASE_GEN","CASE_INS"}
AMOUNT={"çok","birçok","fazla","az","birkaç","birer","bir","bazı","pek","hiçbir"}


def word(u):
    return lower(u["raw"])


def span(seq,i,step):
    """Sayı, yalnız nicelik ipucu verir. Eksik ya da hizasız sözcük atlanmaz."""
    for distance in range(1,7):
        j=i+step*distance
        if j<0 or j>=len(seq):
            break
        u=seq[j]
        if u["group"] is None or u["group"]!=seq[i]["group"] or word(u) in LIMITS:
            break
        if not paths(u) and not u["raw"].isdecimal():
            break
        if predicate_keys(u) and not (nominal(paths(u)) or modifier(u)):
            if step==1:
                yield u
            break
        yield u


def final(u,*options):
    return any(parse(k)[3] in options for k in paths(u))


def bare_name(u):
    return u["raw"][:1].isupper() and any(parse(k)[1]=="PROPN" and parse(k)[3]=="PROPN"
                                           and not tags(k) for k in paths(u))


def possessors(u):
    return {tags(k)[-1] for k in nominal(paths(u)) if tags(k) and tags(k)[-1].startswith("POSS_")}


def part(u):
    return any(parse(k)[1]=="VERB" and parse(k)[3] in {"ADJ","NOUN"}
               and any(t.startswith("PART_") for t in tags(k)) and not CASE.intersection(tags(k))
               for k in paths(u))


def quantity(u):
    return word(u).isdecimal() or word(u) in AMOUNT or final(u,"NUM")


def quantitative(left):
    head=left[0]
    if not (noun(head) or bare_name(head) or possessors(head)):
        return
    for j,u in enumerate(left[1:5],1):
        between=left[1:j]
        if not quantity(u):
            continue
        if word(u)=="bir" and not (bare_name(head) or (head["raw"][:1].isupper() and noun(head))):
            continue
        if all(word(x) in {"de","da"} or modifier(x) or bare_name(x) or
               (noun(x) and (possessors(head) or word(u).isdecimal())) for x in between):
            return "sayı veya nicelik belirten sözcük ve ad öbeği"


def possession(left,conditional):
    head=left[0]
    persons=possessors(head)
    if not persons:
        return
    if any(p.startswith(("POSS_1_","POSS_2_")) for p in persons) and not predicate_keys(head):
        return "birinci veya ikinci kişi iyeliği"
    if conditional and len(left)>1 and word(left[1])=="eğer":
        return "koşul bağlacı ve iyelik"
    if len(left)>1 and case(left[1],"CASE_INS"):
        return "birliktelik ve iyelik"
    for j in (1,2,3):
        if len(left)<=j:
            break
        if (case(left[j],"CASE_GEN") or case(left[j],"CASE_LOC")) and all(
                modifier(u) or noun(u) for u in left[1:j]):
            return "ilgi veya bulunma öbeğinden sonra iyelik"


def question(left,conditional):
    head=left[0]
    if word(head) in {"kim","kimler","ne","neler"} and final(head,"PRON","NOUN"):
        if conditional or word(head).startswith("kim"):
            return "belirsiz kişi veya nesne sorusu"
    if len(left)>1 and word(left[1])=="ne" and possessors(head):
        return "soru niteleyicisi ve iyelikli ad"
    if conditional and part(head) and (case(head,"NUMBER_PL") or any(
            case(u,"CASE_ACC") or possessors(u) for u in left[1:3])):
        return "adlaşmış sıfat-fiil ve koşul"


def imperative(u):
    return any("TAM_IMP" in tags(k) and any(t in tags(k) for t in ("AGR_2_PLUR","AGR_2_SING"))
               and parse(k)[3]=="VERB" for k in paths(u))


def scope(left,right,conditional,initial):
    if left:
        head=left[0]
        if conditional and len(right)>=2 and noun(head) and word(right[0]) in {"bu","şu","o"} and word(right[1])==word(head):
            return "koşul sonrasında göstericiyle yinelenen ad"
        if noun(head) and any(case(u,"CASE_LOC") and all(word(z) in {"da","de","yalnız","sadece"}
                                for z in left[1:j]) for j,u in enumerate(left[1:5],1)):
            return "bulunma ve sınırlayıcılarla kurulan ad öbeği"
        if len(left)>=2 and word(head) in {"da","de"} and case(left[1],"CASE_LOC"):
            return "bulunma öbeği ve ekleme bağlacı"
    if initial and conditional:
        if len(right)>=3 and word(right[0]).isdecimal() and all(noun(u) for u in right[1:3]):
            return "liste başında koşul ve sayılı öbek"
        if any(case(u,"CASE_ACC") for u in right[:3]) and any(imperative(u) for u in right[1:]):
            return "baştaki koşuldan sonra nesne ve emir"


def evaluate(seq,i):
    u=seq[i]
    roots,verbs=split(paths(u))
    left=list(span(seq,i,-1))
    right=list(span(seq,i,1))
    conditional=word(u)=="varsa"
    initial=i==0 or seq[i-1]["raw"] in {"·","•"}
    evidence={}
    def finish(decision,blocked=False):
        return dict(decision=decision,evidence=evidence,blocked=blocked,
                    left=[v["raw"] for v in reversed(left)],right=[v["raw"] for v in right])
    if not target(u) or not (roots or verbs):
        return finish(defer("kapsam dışında veya tam yol yok"))
    if left:
        for name,why in ((QUANT,quantitative(left)),(POSS,possession(left,conditional)),
                         (QUERY,question(left,conditional))):
            if why:
                evidence[name]=why
    clue=scope(left,right,conditional,initial)
    if clue:
        evidence[SCOPE]=clue
    if left:
        head=left[0]
        goal=case(head,"CASE_DAT")
        through_time=(len(left)>1 and word(head) in TIME and final(head,"ADJ","ADV")
                      and case(left[1],"CASE_DAT"))
        if goal or through_time:
            if evidence or (goal and (noun(head) or bare_name(head) or possessors(head))):
                return finish(defer("yönelme ile öbek kanıtı yarışıyor"),True)
            return finish(result(ARRIVE,"yakın yönelme",verbs) if verbs else defer("hareket yolu yok"))
        if evidence and any(case(v,"CASE_DAT") for v in left[1:]):
            return finish(defer("öbekten önce olası varış yeri"),True)
    if evidence and roots:
        return finish(result(EXIST," / ".join(evidence.values()),roots))
    return finish(defer("varlık yolu yok" if evidence else "yeterli öbek kanıtı yok"))
