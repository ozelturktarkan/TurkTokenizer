"""Aynı çiftte iki yön. Adres, etiket, grup, puan ve eski başarı girdisi yok."""
from experiments.p546_ortak_baglam.baglam import Word,path,window,lower
from experiments.p549_kok_ve_yan_cumle.bag import (
    inspect,pairs,pair_for,physical,nominal,finite,passive_report,reporting,SAY,P3,DETERMINERS)


def evidence(role,reason,support="",strong=False,head="",via=()):
    return dict(group=role,why=reason,support=support,strong=bool(strong),head=head,via=list(via))


def modal_report(word):
    # Edilgenlik, bildirim, yeterlik ve kişi aynı fiziksel çözümleme yolunda aranır.
    return word.complete and any(p.pos=="VERB" and lower(p.root) in SAY and finite(p) and
              {"VOICE_PASS","ABILITY"}<=set(p.tags) for p in word.paths)


def plural_rival(w):
    stems={lower(p.root)for p in nominal(w)if p.tags==("NUMBER_PL",)}
    finite_paths=[p for p in w.paths if finite(p)]
    return w.complete and len(stems)==1 and bool(finite_paths) and all(
        p.pos=="NOUN" and lower(p.root)in stems and "MAKE"in p.tags for p in finite_paths)


def participle(w,poss):
    return w.complete and any(p.pos=="VERB" and p.end in ("ADJ","NOUN") and
        p.chain[-2:]==(("PART_DIK",p.end),(poss,"-"))for p in w.paths)


def has_reporting_head(seq):
    return reporting(seq) and all(t.complete for t in seq[:2]) and any(
        "CASE_LOC" in p.tags and P3.intersection(p.tags)for p in nominal(seq[0]))


def bridge(w,nxt):
    # Örneğin yalın ad + üçüncü kişi iyeliği veya -An + ad.
    if not (w.complete and nxt.complete):
        return ""
    if any(not p.tags for p in nominal(w)) and any(P3.intersection(p.tags)for p in nominal(nxt)):
        return "tamlamada ad"
    if nominal(nxt) and any(p.pos=="VERB" and p.end=="ADJ" and p.chain[-1:]==(("PART_AN","ADJ"),)
                            for p in w.paths):
        return "ad önünde sıfat-fiil"
    return ""


def shared(right,poss):
    n=2 if [w.form for w in right[:2]]==["ya","da"] else 1
    if not all(w.complete for w in right[:n]):
        return evidence("sınır","Bağlaç araması eksik")
    seq=window(right[n:])
    via=[]
    for j,w in enumerate(seq[:10]):
        tail=seq[j+1:]
        if participle(w,poss):
            if has_reporting_head(tail):
                return evidence("ortak bildirim","Uyumlu iki yan cümle bildirim adına bağlanıyor",
                                "NOUN",True,tail[1].raw,via+[w.raw,tail[0].raw])
            if tail and passive_report(tail[0]):
                return evidence("ortak yüklem","İkinci yan cümlenin ardından edilgen bildirim var",
                                "NOUN",modal_report(tail[0]),tail[0].raw,via+[w.raw])
            for t in tail[:4]:
                if t.form in DETERMINERS:
                    continue
                if nominal(t) and (not t.finite() or plural_rival(t)):
                    return evidence("ortak ad","Uyumlu fiilimsilerden sonra olası ortak ad",
                                    "ADJ",False,t.raw,via+[w.raw])
                if t.finite() or not any(p.end=="ADJ"for p in t.paths):
                    break
            return evidence("eşgüdüm","İkinci fiilimsi var, ortak baş belirsiz",head=w.raw,via=via)
        if w.has("PART_DIK"):
            return evidence("sınır","İkinci fiilimsinin kişi veya dış çekimi farklı",head=w.raw,via=via)
        if w.finite():
            why=bridge(w,tail[0]) if tail else ""
            if not why:
                return evidence("sınır","Öbekle açıklanamayan çekimli fiil rakibi",head=w.raw,via=via)
            via.append(w.raw+" ("+why+")")
    return evidence("sınır","Aynı bağlamda ikinci uyumlu fiilimsi bulunmadı",via=via)


def conditional(right):
    # Takdirde/halinde/durumunda tek başına yeterli değil. Ana yargı ve açık sınır aranır.
    w=right[0]
    if not any(lower(p.root)in {"takdir","hâl","hal","durum"} and "CASE_LOC"in p.tags for p in nominal(w)):
        return None
    if w.form not in {"takdirde","hâlinde","halinde","durumunda"}:
        return None
    comma=len(right)>1 and right[1].raw=="," and right[1].complete
    remainder=window(right[2:] if comma else right[1:])
    tail=next((t for t in remainder[:11] if t.finite() and not nominal(t)),None)
    return evidence("koşul","Kalıp, virgül ve sonraki çekimli yüklem" if comma and tail else
                    "Koşul olası, açık ayrım veya sonraki yüklem eksik",
                    "NOUN",comma and tail,w.raw,[tail.raw] if tail else [])


def plural_evidence(right,poss):
    head=right[0]
    # Virgülden sonraki koşut olay, baştaki çoğul ad yorumunu destekleyebilir.
    marked=len(right)>2 and right[1].raw=="," and right[1].complete
    rest=window(right[2:]) if marked else ()
    parallel=bool(rest and any(p.pos=="VERB" and "PART_DIK" in p.tags and
             poss in p.tags and "CASE_DAT"in p.tags for p in rest[0].paths))
    pred=any(w.finite() for w in rest[1:4])
    strong=parallel and pred
    why=("Çoğul ad, koşut iyelikli yönelme ve ayrı yüklem" if strong else
         "Yalın çoğul ve türemiş fiil yarışıyor, bağımsız bağ zayıf")
    return evidence("çoğul baş",why,"ADJ",strong,head.raw,[rest[0].raw] if parallel else [])


def refine(right,poss,old):
    fallback=evidence(old["role"],old["why"],old["support"],old["strong"],old["head"])
    if not right or not right[0].complete:
        return fallback
    w=right[0]
    if w.form in {"ve","veya","yahut"} or [t.form for t in right[:2]]==["ya","da"]:
        return shared(right,poss)
    if passive_report(w):
        strong=modal_report(w) and not nominal(w)
        return evidence("edilgen bildirim","Çekimli bildirimde edilgenlik ve yeterlik aynı yolda"
                        if strong else "Bildirim içerik okumasını destekliyor, tek başına tür değiştirmiyor",
                        "NOUN",strong,w.raw)
    if plural_rival(w):
        return plural_evidence(right,poss)
    condition=conditional(right)
    if condition:
        return condition
    if has_reporting_head(window(right)):
        return evidence("bildirim adı","İyelik, bulunma ve bildirim adı birlikte","NOUN",True,right[1].raw,[w.raw])
    if old["role"]=="içerik" and old["strong"]:
        return evidence("içerik","İlişki sözcüğünün çekimi doğrulanamadı","NOUN",False,old["head"])
    if old["role"]=="niteleme" and any("CASE_LOC"in p.tags for p in nominal(w)):
        return evidence("yer başı","Bulunma hâlli ad ve niteleme olasılığı","ADJ",False,w.raw)
    return fallback


def choose(first,facts,right):
    pair=pair_for(first,facts["pool"])
    e=evidence("çift dışında","İlk tercihin aynı kök ve çekimli karşılığı yok")
    if pair:
        e=refine(right,path(first).tags[-1],facts["evidence"])
    root=facts["root"]
    broad=first
    if pair and e["support"]:
        broad=pair[0 if e["support"]=="NOUN" else 1]
    allow=bool(pair and e["support"] and e["strong"] and not root["options"])
    return dict(first=first,selected=broad if allow else first,broad=broad,allowed=allow,
                root_guard=bool(root["options"]),evidence=e)
