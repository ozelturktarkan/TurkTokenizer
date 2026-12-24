"""Ortak kişi karşılaştırması. Yeni karar yalnız ham bağlam ve sabit okumalara dayanır."""
from collections import defaultdict
from experiments.p510_kok_siniri_cekim.bag import axes,fold,unpack
from experiments.p510_kok_siniri_cekim.kisi import SECOND,THIRD,PRONOUNS

UNITS=frozenset("milimetre santimetre desimetre metre kilometre mil adım gram kilogram ton litre saniye dakika saat gün hafta ay yıl".split())


def paired(views):
    """-ki, ara türler ve son tür dahil yalnız iyelik kişisinde ayrılan yollar."""
    variants=defaultdict(dict)
    for view in views:
        head,poss,case,_,end,tail=axes(view)
        if poss not in ((SECOND,),(THIRD,)):
            continue
        masked=tuple(("POSS" if m in (SECOND,THIRD) else m,p) for m,p in tail)
        variants[head,masked,end][poss[0]]=view
    return [(g[SECOND],g[THIRD]) for _,g in sorted(variants.items()) if len(g)==2]


def zone(pairs):
    if not pairs:
        return "dışarıda"
    if any("CASE_LOC" in axes(a)[2] for a,b in pairs):
        return "bulunma"
    return "karşılaştırma"


def inspect(words,i,pairs,lex,old):
    """Kişi işaretini ölç. Bir anahtarı seçme, eleme veya değiştirme."""
    def result(reason,person="",proof="",level="açık değil"):
        return dict(rule=reason,person=person,proof=proof,strength=level)
    def previous():
        return result(old["cue"],old["suggest"],old["evidence"],
                      "önceki ipucu" if old["suggest"] else "açık değil")
    def opts(j):
        if not 0<=j<len(words):
            return set()
        return {(root,p,tuple(m for m,o in chain),end)
                for root,p,chain,end in map(unpack,lex.get(words[j],()))}
    def plain(j,pos,chain=()):
        return any(p==end==pos and seq==chain for root,p,seq,end in opts(j))
    def common(j):
        return plain(j,"NOUN")
    def proper(j):
        return j>=0 and words[j][:1].isupper() and plain(j,"PROPN")
    if not pairs:
        return result("kişi çifti yok")
    if i==0:
        return previous()

    left=words[i-1]
    low=fold(left)
    local=zone(pairs)=="bulunma"
    if low in PRONOUNS:
        p=PRONOUNS[low]
        return result("yakın zamir",p,left,"zamir") if p in (SECOND,THIRD) else previous()
    if low=="kendi":
        return previous()
    # İki büyük harfli sözcüğün ikisi de yalın cins adıysa özel ad dizisi kesinleşmez.
    if (i>=2 and old["cue"]=="özel ad dizisi" and
            all(common(j) and proper(j) for j in (i-2,i-1))):
        return result("başlık veya ortak ad sınırı",proof=" ".join(words[i-2:i]))
    quoted=left[:1].isupper() and ("'" in left or "’" in left)
    if quoted and plain(i-1,"PROPN",("CASE_GEN",)):
        return result("özel ad ve ilgi",THIRD,left,"açık ilgi")
    if old["suggest"]:
        return previous()

    # Yeni, zayıf ipuçlarında yakındaki ikinci kişi veya başka kişi tamlayıcısını ezme.
    for j in range(i-2,max(i-6,-1),-1):
        if not words[j][:1].isalnum() or fold(words[j]) in ("ve","veya","ama","fakat"):
            break
        if fold(words[j]) in PRONOUNS:
            return result("uzak zamir, bağ belirsiz",proof=" ".join(words[j:i]))

    if quoted and plain(i-1,"PROPN",(THIRD,"CASE_GEN")):
        # Önceki iyelik, özel adın içindeki tamlamaya ait olabilir.
        return result("özel ad içinde iyelik ve ilgi",THIRD,left,"iç içe ilgi")
    if quoted:
        return result("özel ad çözümü yetersiz",proof=left)
    gen=plain(i-1,"NOUN",("CASE_GEN",))
    nested=plain(i-1,"NOUN",(THIRD,"CASE_GEN"))
    if gen or nested:
        if any(p in ("PRON","NOUN","PROPN") and
               (seq in ((SECOND,),("POSS_1_SING",)) or (seq and seq[0] in (SECOND,"POSS_1_SING") and seq[-1]=="CASE_GEN"))
               for _,p,seq,_ in opts(i-1)):
            return result("tamlayanda kişi rakibi",proof=left)
        return result("ad içinde iyelik ve ilgi" if nested else "yalın ad ve ilgi",
                      THIRD,left,"ilgi adayı")
    if local and i>=2:
        number=words[i-2].isdecimal() or plain(i-2,"NUM")
        if number and low in UNITS and common(i-1):
            return result("sayı ve ölçü birimi",THIRD," ".join(words[i-2:i]),"ölçü ipucu")
        if (common(i-2) and plain(i-1,"NOUN",(THIRD,)) and not plain(i-1,"NOUN",("CASE_ACC",))
                and not plain(i-1,"NOUN",(SECOND,)) and not proper(i-2)):
            return result("iç içe ad tamlaması",THIRD," ".join(words[i-2:i]),"dolaylı")
    return previous()
