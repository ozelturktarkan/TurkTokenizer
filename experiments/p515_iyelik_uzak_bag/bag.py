"""Yerel bağ kanıtları. Hiçbir işlev kaynak etiketi, konum kimliği veya seçim puanı almaz."""
from experiments.p510_kok_siniri_cekim.bag import fold,unpack
from experiments.p512_tamlayan_zarf_bagi.bag import (
    SECOND,THIRD,GEN,PRONOUNS,BREAK,parse,plain,finite,verbal,owner,
)

MAX_GAP=4
STOP=BREAK|{"ki","oysa","çünkü","ama","de","da","ise","sonra"}


def kind(pairs):
    """İki kişi arasında eşleştirilmiş bütün başların ortak okuması."""
    kinds=set()
    for a,b in pairs:
        start,seq,end=parse(a)
        if verbal((start,seq,end))==SECOND and verbal(parse(b))==THIRD:
            kinds.add("fiilimsi")
        elif start==end=="NOUN" and seq[:-2] in ((),("NUMBER_PL",)):
            kinds.add("ad")
        else:
            kinds.add("diğer")
    return kinds.pop() if len(kinds)==1 else "karma"


def senin(options):
    for k in options:
        root,_,_,_=unpack(k)
        if fold(root)=="sen" and parse(k)==("PRON",(GEN,),"PRON"):
            return True
    return False


def left_info(words,i,left):
    """Hemen soldaki ilgi için bağımsız tanı. İç iyeliği dış tamlayanla karıştırma."""
    if not i:
        return "başlangıç"
    w=words[i-1]
    if fold(w) in PRONOUNS:
        return "kişi zamiri"
    gen=[(start,seq,end) for start,seq,end in left if end in {"NOUN","PROPN","PRON"} and seq[-1:]==(GEN,)]
    if gen:
        if any(end=="PROPN" for _,_,end in gen) and ("'" in w or "’" in w):
            return "kesmeli özel ad ve ilgi"
        if any(any(m.startswith("POSS_") for m in seq[:-1]) for _,seq,_ in gen):
            return "iç iyelik ve dış ilgi"
        if any(start=="VERB" for start,_,_ in gen):
            return "eylem adı ve ilgi"
        return "ilgi adayı"
    if (i>=2 and words[i-2][:1].isupper() and w[:1].isupper()
            and any(end=="NOUN" and seq[-1:]==(THIRD,) for _,seq,end in left)):
        return "özel ad dizisi adayı"
    return "açık ilgi yok"


def predicate(words,i,options):
    """Sağdaki ilk olası çekimli eylem. Kişisi iyeliği tek başına belirlemez."""
    for j in range(i+1,min(len(words),i+4)):
        if not words[j][:1].isalnum() or fold(words[j]) in BREAK:
            break
        readings=options(j)
        if not readings:
            break
        verbs=[seq for _,seq,end in readings if end=="VERB" and any(m.startswith("TAM_") for m in seq)]
        if verbs:
            marks={m for seq in verbs for m in seq if m.startswith("AGR_")}
            if "AGR_2_SING" in marks:
                return "ikinci tekil" if len(marks)==1 and len(verbs)==len(readings) else "ikinci tekil rakibi"
            return "başka yüklem"
    return ""


def bridge(words,start,i,head,options):
    """İyelikli başa ulaşmadan önceki engeli veya geçişi döndür."""
    modes=[]
    for j in range(start+1,i):
        w=words[j]
        low=fold(w)
        opts=options(j)
        if not w.isalpha() or low in STOP:
            return "sınır"
        if low in PRONOUNS or low in {"kendi","sen","o","ben","siz","biz","onlar"}:
            return "araya zamir girdi"
        if not opts:
            return "ara aday eksik"
        if any(end=="VERB" and any(m.startswith("TAM_") for m in seq) for _,seq,end in opts):
            return "araya yüklem girdi"
        if owner(opts) or any(m.startswith("POSS_") for _,seq,_ in opts for m in seq):
            return "rakip tamlayan veya baş"
        if plain(opts,"ADP"):
            return "ilgeç"
        if low=="ne" and plain(opts,"PRON") and (plain(opts,"ADV") or plain(opts,"ADJ")):
            modes.append("soru")
        elif plain(opts,"CONJ") or plain(opts,"PRON"):
            return "bağlaç veya zamir"
        elif any(start_pos=="VERB" and end=="NOUN" and seq[-1:]==("INF_MAK",)
                 for start_pos,seq,end in opts):
            modes.append("mastar")
        elif any(end in ("NOUN","PROPN") for _,_,end in opts):
            return "ara ad rakibi"
        elif plain(opts,"ADV") or plain(opts,"ADJ"):
            modes.append("niteleyici")
        else:
            return "ara tür belirsiz"
    if "mastar" in modes or "soru" in modes:
        if (head=="fiilimsi" and modes[-1]=="mastar" and modes.count("mastar")==1
                and modes.count("soru")<=1 and ("soru" not in modes or modes[-2]=="soru")):
            return "mastar ve fiilimsi"
        return "mastar veya soru kapsamı"
    if modes and head in {"ad","fiilimsi"}:
        return "niteleyici ve "+head
    return "baş kesinleşmedi"


def examine(words,i,pairs,lex):
    def options(j):
        return {parse(k) for k in lex.get(words[j],())} if 0<=j<len(words) else set()
    head=kind(pairs)
    target=options(i)
    left=options(i-1)
    info=left_info(words,i,left)
    pred=predicate(words,i,options)
    start=next((j for j in range(i-1,max(-1,i-MAX_GAP-2),-1) if fold(words[j])=="senin"),None)
    def result(reason,signal=""):
        gap=i-start-1 if start is not None else -1
        begin=start if start is not None else max(0,i-2)
        return dict(head=head,local=info,owner=owner(left),predicate=pred,gap=gap,
                    loose=SECOND if gap>0 else "",signal=signal,reason=reason,
                    evidence=" ".join(words[begin:i+1]))
    if start is None:
        if info not in ("başlangıç","açık ilgi yok"):
            return result("yakın tamlayan olasılığı")
        if pred.startswith("ikinci tekil"):
            return result("yalnız yüklem kişisi")
        return result("uzak ikinci tekil zamiri yok")
    if not senin(lex.get(words[start],())):
        return result("zamir yolu eksik")
    if start==i-1:
        return result("bitişik zamir")
    if not pairs or head not in ("ad","fiilimsi"):
        return result("karma veya farklı baş")
    if (plain(target,"ADV") or plain(target,"ADP") or
            any(finite(o) or (o[2]=="VERB" and "TAM_IMP" in o[1]) for o in target)):
        return result("hedefte başka görev")
    mode=bridge(words,start,i,head,options)
    if mode in {"mastar ve fiilimsi","niteleyici ve ad","niteleyici ve fiilimsi"}:
        return result(mode,SECOND)
    return result(mode)


def combine(previous,signal):
    if previous:
        return dict(person=previous,source="P514",conflict=bool(signal and signal!=previous))
    return dict(person=signal,source="uzak bağ" if signal else "çekimser",conflict=False)
