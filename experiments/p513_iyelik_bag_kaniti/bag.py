"""Ham sözcükler ve sabit adaylardan ek bağlam çıkar. Eski ipucu ayrı birleştirilir."""
from experiments.p510_kok_siniri_cekim.bag import axes,fold,unpack
from experiments.p512_tamlayan_zarf_bagi.bag import (
    SECOND,THIRD,PRONOUNS,parse,plain,owner,finite,verbal,CASES,GEN,
)

ACC="CASE_ACC"
DAT="CASE_DAT"
ABL="CASE_ABL"


def paired_case(pairs):
    """Kişi dışında tüm olayları ve son türü eş olan tek iyelik-hâl dizisi."""
    tails=set()
    for second,third in pairs:
        a,b=axes(second),axes(third)
        if a[0]!=b[0] or a[4]!="NOUN" or b[4]!="NOUN":
            return ""
        left,right=a[5],b[5]
        if (len(left)!=2 or len(right)!=2 or left[0][0]!=SECOND or right[0][0]!=THIRD
                or left[0][1]!=right[0][1] or left[1]!=right[1] or right[1][0] not in CASES):
            return ""
        tails.add(right)
    return next(iter(tails))[1][0] if len(tails)==1 else ""


def signal(words,i,pairs,lex):
    def note(rule,positive=False,begin=-1,end=0):
        return dict(signal=THIRD if positive else "",reason=rule,
                    proof=" ".join(words[max(0,i+begin):i+end+1]) if pairs else "")
    def raw(k):
        return words[i+k] if 0<=i+k<len(words) else ""
    def options(k):
        return {parse(t) for t in lex.get(raw(k),())}
    if not pairs:
        return note("çift dışı")
    if not i:
        return note("sol bağlam yok")
    target=options(0)
    left=options(-1)
    if plain(target,"ADV"):
        return note("eksiz zarf adayı")
    if fold(raw(-1)) in PRONOUNS or fold(raw(-1))=="kendi":
        return note("kişi veya dönüşlülük zamiri")
    kind=owner(left)
    if not kind:
        return note("ilgi yok")
    if kind not in {"yalın iyelik rakibi","dış ilgi ortak"}:
        return note(kind)
    for j in range(-2,-min(5,i)-1,-1):
        if not raw(j)[:1].isalnum() or fold(raw(j)) in {"ve","veya","ama","fakat","ancak","çünkü"}:
            break
        if fold(raw(j)) in PRONOUNS:
            return note("önceki zamirin kapsamı belirsiz",begin=j)
    case=paired_case(pairs)
    if not case or not all(any(end=="NOUN" and seq[-2:]==(p,case) for _,seq,end in target)
                           for p in (SECOND,THIRD)):
        return note("ortak ad zinciri yetersiz")
    one,two=options(1),options(2)
    if not raw(1) or not raw(1)[:1].isalnum() and raw(1)!=",":
        return note("öbek sınırı")
    if not one and raw(1)!=",":
        return note("komşu eksik")
    if any(verbal(o) for o in one):
        return note("iyelikli fiilimsi rakibi",end=1)
    particle=fold(raw(1)) in {"de","da"} and plain(one,"CONJ")
    demonstrative=("PRON",(GEN,),"PRON") in left and any(
        fold(unpack(t)[0]) in {"bu","şu","o"} and parse(t)==("PRON",(GEN,),"PRON")
        for t in lex.get(raw(-1),()))
    # İşaret zamiriyle eş sesli bir ad bulunduğunda sağdan ayrıca eylem kanıtı ara.
    if demonstrative and case==ACC:
        after=two if particle else one
        if (not any(verbal(r) for r in after) and
                any(finite(r) or (r[2]=="VERB" and r[1][-2:]==("TAM_IMP","AGR_3_SING"))
                    for r in after)):
            return note("işaret zamiri ve yüklem",True,end=2 if particle else 1)
    if case==GEN and particle and any(end=="NOUN" and seq[-2:]==(THIRD,"CASE_INS")
                                     for _,seq,end in two):
        return note("ilgi, bağlaç ve iyelikli ad",True,end=2)
    if raw(1)==",":
        if (i>=2 and fold(raw(-2))==fold(raw(2)) and fold(raw(2)) in {"ne","hem","ya"}
                and plain(two,"CONJ") and case==ACC):
            return note("tekrarlanan bağlaç",True,-2,2)
        if (case in {ACC,DAT,ABL} and not any(verbal(r) or finite(r) for r in two)
                and any(end=="NOUN" and seq[-2:]==(THIRD,case) for _,seq,end in two)):
            return note("virgülle sıralı aynı hâl",True,end=2)
        return note("sıralama belirsiz",end=1)
    if not raw(2)[:1].isalnum() or not two:
        return note("sağ bağlam sınırlı")
    if any(verbal(r) for r in two):
        return note("ikinci sözcükte fiilimsi rakibi",end=2)
    if case==DAT and plain(one,"ADP") and any(finite(r) for r in two):
        return note("yönelme, ilgeç ve yüklem",True,end=2)
    if (case==ACC and any(end=="NOUN" and seq[-1:]==(DAT,) for _,seq,end in one)
            and any(start=="VERB" and end=="ADV" and seq and seq[-1].startswith("CONV_")
                    for start,seq,end in two)):
        return note("belirtme, yönelme ve zarf-fiil",True,end=2)
    if (case==ABL and any(start=="VERB" and end=="ADJ" and seq[-1:]==("PART_AN",)
                           for start,seq,end in one)
            and any(end=="NOUN" and "NUMBER_PL" in seq for _,seq,end in two)):
        return note("ayrılma, sıfat-fiil ve çoğul ad",True,end=2)
    return note("ek bağlam yetersiz")


def combine(old,cue):
    """P512'ye yalnız çekimserken ek ipucu ver. Çatışmayı ayrıca kaydet."""
    if old["person"]:
        return dict(person=old["person"],source="P512",
                    conflict=bool(cue["signal"] and old["person"]!=cue["signal"]))
    eligible=(old["proximity"]==THIRD and old["attachment"]=="ertelendi"
              and not old["adverb"] and not old["right"] and not old["offset"])
    if eligible and cue["signal"]:
        return dict(person=cue["signal"],source="ek bağlam",conflict=False)
    return dict(person="",source="çekimser",conflict=False)
