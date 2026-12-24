"""Mevcut tek bir çiftin çekimlerini koruyarak ek okuma ara."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import parse_key

MODES=("once","eylem","zamir","ortak")
KINDS=("sol_eylem","sag_eylem","zamir","zamir_eylem","yan")
PL,GEN,SG3,PL3="NUMBER_PL","CASE_GEN","POSS_3_SING","POSS_3_PLUR"
NAMES={"VN_IS","VN_MA"}
PARTS={"PART_DIK","PART_FUT"}
VOICE={"VOICE_CAUS","VOICE_PASS","VOICE_REFL","VOICE_RECIP"}


def layers(key):
    start,tags,end=parse_key(key)
    i=len(tags)
    while i and (tags[i-1]==PL or tags[i-1].startswith(("CASE_","POSS_"))):
        i-=1
    return start,tags[:i],tags[i:],end


def third(tail):
    # Dış hâl, sayı ve iyelik aynı fiziksel yolda kalır.
    seq=tail[1:] if tail[:1]==(PL,) else tail
    if seq and seq[0] in (SG3,PL3) and (len(seq)==1 or len(seq)==2 and seq[1].startswith("CASE_")):
        return seq[0]
    return None


def derived(shape,tags):
    start,stem,_,end=shape
    return (start=="VERB" and bool(stem) and stem[-1] in tags and
            all(t in VOICE for t in stem[:-1]) and
            (end=="NOUN" or end=="ADJ" and stem[-1] in PARTS))


def pronoun(key):
    return layers(key)==("PRON",(),(PL,GEN),"PRON") and json.loads(key)[0].lower()=="o"


def expand(pairs,left,right):
    # Her yeni çift tek bir dayanakla açıklanmalı. Bağımsız uç listeleri çarpılmaz.
    prior={tuple(p) for p in pairs}
    added={k:{} for k in KINDS}
    def offer(kind,a,b,i):
        if (a,b) not in prior:
            added[kind].setdefault((a,b),i)
    l={k:layers(k) for k in sorted(set(left))}
    r={k:layers(k) for k in sorted(set(right))}
    prons=[k for k in l if pronoun(k)]
    names=[k for k,s in l.items() if derived(s,NAMES) and s[2]==(PL,GEN)]
    for i,(a,b) in enumerate(pairs):
        ls,rs=l[a],r[b]
        if ls[2]!=(PL,GEN) or ls[3] not in ("NOUN","PRON","PROPN"):
            continue
        person=third(rs[2])
        if not person:
            continue
        bare=rs[0]=="NOUN" and not rs[1] and rs[3]=="NOUN"
        if ls[0]=="NOUN" and not ls[1] and ls[3]=="NOUN":
            for k in names:
                offer("sol_eylem",k,b,i)
        # Çoğul o zamirinin kendisi ve çoğul iyelikli baş aynı adreste mevcut olmalı.
        pron_ok=person==PL3 and (bare or rs[0]==rs[3]=="PRON" and not rs[1])
        if pron_ok:
            for k in prons:
                offer("zamir",k,b,i)
        for k,s in r.items():
            if s[2]!=rs[2]:
                continue
            if bare and derived(s,NAMES):
                offer("sag_eylem",a,k,i)
                if pron_ok:
                    for p in prons:
                        offer("zamir_eylem",p,k,i)
            if (bare or rs[:2]==("ADJ",("ZERO_NOUN",)) and rs[3]=="NOUN") and derived(s,PARTS):
                offer("yan",a,k,i)
    return {kind:[[a,b,i] for (a,b),i in sorted(rows.items())] for kind,rows in added.items()}


def choices(pairs,extra):
    base={tuple(p) for p in pairs}
    sets={k:{(a,b) for a,b,_ in xs} for k,xs in extra.items()}
    vn=sets["sol_eylem"]|sets["sag_eylem"]
    pron=sets["zamir"]
    return dict(once=base,eylem=base|vn,zamir=base|pron,
                ortak=base|vn|pron|sets["zamir_eylem"]),sets["yan"]
