"""Adres ve etiket almayan tamlayan karşılaştırması. Seçim üretmez."""
from functools import lru_cache
from experiments.p510_kok_siniri_cekim.bag import axes,fold,unpack
from experiments.p511_bulunma_iyelik.kisi import SECOND,THIRD,PRONOUNS

GEN="CASE_GEN"
CASES={GEN,"CASE_ACC","CASE_DAT","CASE_LOC","CASE_ABL","CASE_INS","CASE_EQU"}
NOM={"NOUN","PROPN","PRON"}
EMBED={"VN_MA","PART_DIK","PART_FUT"}
BREAK={"ve","veya","ama","fakat","ancak","ile","hatta","çünkü","ya","yahut"}
PERSONAL={SECOND,"POSS_1_SING","POSS_1_PLUR","POSS_2_PLUR"}


@lru_cache(maxsize=32768)
def parse(k):
    root,start,chain,end=unpack(k)
    return start,tuple(m for m,_ in chain),end


def plain(options,pos):
    return (pos,(),pos) in options


def owner(options):
    """İçteki iyelik ile en dıştaki ilgiyi birbirinden ayır."""
    names=[seq for start,seq,end in options if end in NOM]
    if not any(s[-1:]==(GEN,) for s in names):
        return ""
    if plain(options,"ADP"):
        return "ilgeç rakibi"
    if plain(options,"NOUN") or plain(options,"PROPN"):
        return "yalın ad rakibi"
    if any(s and s[-1] in PERSONAL for s in names):
        return "yalın iyelik rakibi"
    if all(s[-1:]==(GEN,) for s in names):
        return "dış ilgi ortak"
    return "diğer hâl rakibi"


def verbal(row):
    start,seq,end=row
    if end!="NOUN":
        return ""
    if seq and seq[-1] in CASES:
        seq=seq[:-1]
    if not seq or not seq[-1].startswith("POSS_"):
        return ""
    who=seq[-1]
    stem=seq[:-1]
    if stem[-1:]==("ZERO_NOUN",):
        stem=stem[:-1]
    return who if stem and stem[-1] in EMBED else ""


def finite(row):
    _,seq,end=row
    return end=="VERB" and any(m.startswith("TAM_") and m!="TAM_IMP" for m in seq)


def action(options):
    return bool(options) and any(finite(r) or
        (r[2] in {"NOUN","ADJ","ADV"} and any(m.startswith(("PART_","CONV_","VN_")) or
         m=="INF_MAK" for m in r[1])) for r in options)


def gap(options):
    return (plain(options,"ADV") or plain(options,"ADJ") or
            any(end=="NOUN" and seq==("CASE_DAT",) for _,seq,end in options))


def right_head(words,i,lex):
    """En çok bir ara sözcük. Eksik komşuyu ve kişi rakibini atlama."""
    for j in range(i+1,min(len(words),i+3)):
        w=words[j]
        if not w[:1].isalnum() or fold(w) in BREAK:
            break
        options={parse(k) for k in lex.get(w,())}
        people={verbal(o) for o in options}-{""}
        if people:
            if THIRD not in people:
                return 0,"kişi uymuyor"
            if len(people)>1 or any(finite(o) for o in options):
                return 0,"fiilimsi belirsiz"
            return j-i,"uyumlu fiilimsi"
        if not gap(options) or owner(options) or any(finite(o) for o in options):
            break
    return 0,""


def inspect(words,i,pairs,lex,previous):
    old=previous["person"]
    left=words[i-1] if i else ""
    owner_type=""
    nearby=old
    rel=""
    is_adv=False
    offset=0
    right=""
    def result(link,why,person="",evidence=""):
        return dict(attachment=link,reason=why,person=person,proof=evidence,
                    owner=owner_type,proximity=nearby,adverb=is_adv,case=rel,
                    offset=offset,right=right,head=words[i+offset] if offset else "")
    def stay():
        return result("önceki" if old else "ertelendi",previous["rule"],old,previous["proof"])
    if not pairs:
        return result("çift dışı","kişi çifti yok")
    target={parse(k) for k in lex.get(words[i],())}
    is_adv=plain(target,"ADV")
    opts={parse(k) for k in lex.get(left,())}
    owner_type=owner(opts)
    if fold(left) in PRONOUNS or fold(left)=="kendi":
        return stay()
    if not owner_type:
        if is_adv and not old:
            return result("ertelendi","zarf adayı, yakın ilgi yok")
        return stay()
    nearby=THIRD
    offset,right=right_head(words,i,lex)
    proof=" ".join(words[i-1:i+offset+1])
    # Eksiz zarf okuması varsa yalnız yakınlıktan ada bağlama.
    if is_adv:
        if offset and owner_type in ("dış ilgi ortak","yalın iyelik rakibi"):
            return result("ilerideki fiilimsi","zarf ve uyumlu fiilimsi",evidence=proof)
        return result("ertelendi","zarf ile ad yarışıyor",evidence=proof)
    if old:
        return stay()
    if owner_type in ("ilgeç rakibi","yalın ad rakibi","diğer hâl rakibi"):
        return result("ertelendi",owner_type,evidence=left)
    # Önceki beş sözcükteki zamirin kapsamı belirsizse öneri verme.
    for j in range(i-2,max(-1,i-6),-1):
        if not words[j][:1].isalnum() or fold(words[j]) in BREAK-{"hatta"}:
            break
        if fold(words[j]) in PRONOUNS:
            return result("ertelendi","önceki zamirin kapsamı açık",evidence=" ".join(words[j:i]))
    tails={tuple(m for m,_ in axes(t)[5]) for _,t in pairs}
    if len(tails)!=1 or any(axes(t)[4]!="NOUN" for _,t in pairs):
        return result("ertelendi","birden çok zincir veya tür",evidence=left)
    tail=next(iter(tails))
    if len(tail)!=2 or tail[0]!=THIRD or tail[1] not in CASES:
        return result("ertelendi","yalın iyelik ve hâl dizisi yok",evidence=left)
    rel=tail[1]
    if not all(any(end=="NOUN" and seq[-2:]==(p,rel) for _,seq,end in target) for p in (SECOND,THIRD)):
        return result("ertelendi","özgün ad yolları eksik",evidence=left)
    if right=="fiilimsi belirsiz":
        return result("ertelendi",right,evidence=left)
    if offset:
        if rel!=GEN:
            return result("ertelendi","iki olası baş",evidence=proof)
        # İlgi taşıyan tamlanan sonraki fiilimsinin tamlayanı da olabilir.
        return result("zincir","iç ad ve dış fiilimsi",THIRD,proof)
    if owner_type=="dış ilgi ortak":
        return result("yakın ad","iç kişiden bağımsız dış ilgi",THIRD,left)
    # Eksiz ikinci kişi rakibine karşı ilave yerel kanıt ara.
    if i>=2 and fold(words[i-2]) in {"bir","bu","şu","o","her","herhangi"}:
        return result("yakın ad","belirleyici ve hâlli ad",THIRD," ".join(words[i-2:i+1]))
    if i+1<len(words) and fold(words[i+1]) not in BREAK:
        following={parse(k) for k in lex.get(words[i+1],())}
        if action(following) and not plain(following,"NOUN") and not plain(following,"ADP"):
            return result("yakın ad","hâlli ad ve eylem",THIRD," ".join(words[i-1:i+2]))
    return result("ertelendi","yalın iyelik rakibi sürüyor",evidence=left)
