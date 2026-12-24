"""Yalnız ham sözcükler ve adaylarla bağ ara. Önceki kişi en son birleştirilir."""
from experiments.p510_kok_siniri_cekim.bag import fold
from experiments.p512_tamlayan_zarf_bagi.bag import SECOND,THIRD,GEN,PRONOUNS,parse,plain,finite
from experiments.p515_iyelik_uzak_bag.bag import MAX_GAP,STOP,senin

INS="CASE_INS"
ACC="CASE_ACC"


def noun_type(k):
    start,seq,end=parse(k)
    if end!="NOUN":
        return ""
    stem=seq[:-2]
    if start=="ADJ" and stem[:1]==("ZERO_NOUN",):
        stem=stem[1:]
    elif start!="NOUN":
        return ""
    return {():"tekil",("NUMBER_PL",):"çoğul"}.get(stem,"")


def examine(words,i,pairs,lex):
    """Birincil açıklama, rakip okuma ve dayanak yollarını birlikte sakla."""
    def keys(j):
        return lex.get(words[j],()) if 0<=j<len(words) else ()
    def opts(j):
        return {parse(k) for k in keys(j)}
    start=next((j for j in range(i-1,max(-1,i-MAX_GAP-2),-1) if fold(words[j])=="senin"),None)
    gap=i-start-1 if start is not None else -1
    simple=[p for p in pairs if noun_type(p[0])]
    plural=[p for p in simple if noun_type(p[0])=="çoğul"]
    all_nouns=bool(simple) and len(simple)==len(pairs)
    # Tam aday grubunda başka tür veya kişi varsa kişi kararını genişletme.
    closed=all_nouns and {k for pair in simple for k in pair}==set(keys(i))
    left=opts(i-1)
    def note(reason,raw="",rival="",support=None,allow=False,at=None):
        anchor=i-1 if at is None else at
        begin=start if start is not None else max(0,anchor)
        pool=pairs if support is None else support
        linked=[pair[int(raw==THIRD)] for pair in pool] if raw else []
        if raw and not linked:
            raise ValueError("Dayanaksız kişi işareti")
        return dict(gap=gap,reason=reason,raw_hint=raw,signal=raw if allow else "",
                    rival=rival,closed=closed,evidence=" ".join(words[begin:i+1]),
                    anchor=words[anchor] if 0<=anchor<i else "",anchor_keys=list(keys(anchor)),left_keys=list(keys(i-1)),
                    target_keys=linked)
    if not i or not pairs:
        return note("sol bağlam veya çift yok")
    if start is not None:
        if not senin(keys(start)):
            return note("zamir çözümü eksik",at=start)
        if gap==0:
            return note("bitişik kişi zamiri",SECOND)
        middle=range(start+1,i)
        for j in middle:
            if not words[j].isalpha() or fold(words[j]) in STOP:
                return note("öbek sınırı",at=j)
            if fold(words[j]) in PRONOUNS or fold(words[j])=="kendi":
                return note("araya zamir girdi",at=j)
        # İç iyelik zamire, dış ilgi sonraki ada bağlanabilir.
        if gap==1 and simple and any(end=="NOUN" and seq[-2:]==(SECOND,GEN)
                                      for _,seq,end in left):
            unanimous=all(end=="NOUN" and seq[-1:]==(GEN,) for _,seq,end in left)
            return note("içte ikinci kişi, dışta ilgi",THIRD,
                        "" if unanimous and closed else "başka zincir var",simple,
                        allow=unanimous and closed)
        for j in middle:
            chart=opts(j)
            if plain(chart,"ADP"):
                return note("ilgeç sınırı",at=j)
            if any(finite(o) for o in chart):
                return note("çekimli eylem sınırı",at=j)
        if gap==1 and any(end=="NOUN" and seq[-2:]==(SECOND,INS) for _,seq,end in left):
            targets=[p for p in simple if parse(p[0])[1][-1]==ACC]
            if targets:
                return note("ortak sahip olasılığı",SECOND,"araç veya birliktelik",targets)
            return note("sıralama için baş belirsiz")
        for j in middle:
            if any(end in ("NOUN","PRON","PROPN") and
                   (seq[-1:]==(GEN,) or any(m.startswith("POSS_") for m in seq))
                   for _,seq,end in opts(j)):
                return note("daha yakın tamlayan veya iyelikli baş",at=j)
        if any(not keys(j) for j in middle):
            return note("ara aday eksik")
        if gap!=1 or not simple:
            return note("ara yapı açık değil")
        if plain(left,"CONJ") or plain(left,"PRON") or plain(left,"PROPN"):
            return note("ara sözcüğün başka görevi var")
        adj=plain(left,"ADJ")
        det=plain(left,"DET")
        noun=plain(left,"NOUN")
        command=any(end=="VERB" and "TAM_IMP" in seq for _,seq,end in left)
        if det and plural:
            return note("belirleyici ve çoğul ad",SECOND,
                        "ara ad veya farklı hedef" if noun or not closed else "",plural,
                        allow=closed and len(plural)==len(pairs) and all(o[0] in {"ADJ","DET"} for o in left))
        if adj:
            clean=all(o==("ADJ",(),"ADJ") for o in left) and closed
            rival="emir adayı" if command else "ara ad adayı" if noun else "" if clean else "farklı okuma"
            return note("sıfat ve ad",SECOND,rival,simple,allow=clean)
        if noun and not command:
            return note("birleşik ad olasılığı",SECOND,"ayrı ad veya öbek",simple)
        return note("ara sözcük bağlanamadı")

    # Solda başka bir kişi zamiri varsa bir adla eş sesliliği tek başına kullanma.
    w=words[i-1]
    if fold(w) in PRONOUNS or fold(w)=="kendi":
        return note("başka kişi veya dönüşlülük zamiri")
    gens=[(root,seq,end) for root,seq,end in left if end in {"NOUN","PROPN","PRON"} and seq[-1:]==(GEN,)]
    if gens:
        rival="ilgi dışı okuma" if len(gens)!=len(left) else ""
        if any(end=="PROPN" for _,_,end in gens) and ("'" in w or "’" in w):
            return note("kesmeli özel ad tamlayanı",THIRD,rival)
        if any(pos=="VERB" and any(m.startswith("VN_") for m in seq) for pos,seq,_ in gens):
            return note("eylem adı tamlayanı",THIRD,
                        "iç iyelik de mümkün" if any(SECOND in seq for _,seq,_ in gens) else rival)
        if all(any(m.startswith("POSS_") for m in seq[:-1]) for _,seq,_ in gens):
            return note("iç iyelikten bağımsız dış ilgi",THIRD,rival)
        return note("ad tamlayanı",THIRD,rival)
    if (i>=2 and words[i-2][:1].isupper() and w[:1].isupper() and plain(opts(i-2),"PROPN")
            and any(end=="NOUN" and seq[-1:]==(THIRD,) for _,seq,end in left)):
        return note("özel ad öbeği",THIRD,"başlık veya belirtme",at=i-2)
    return note("açık bağ yok")


def combine(previous,hint):
    """Ham yorum ve korumalı öneri ayrı. Eski kararlar bu incelemede sabit."""
    person=previous or hint["signal"]
    return dict(person=person,source="P515" if previous else "öbek" if person else "çekimser",
                conflict=bool(previous and hint["raw_hint"] and previous!=hint["raw_hint"]))
