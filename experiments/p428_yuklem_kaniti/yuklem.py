"""Yalnız P427'nin kaydettiği çekimli yolların bağlam desteğini sorgular."""
import json
from experiments.p420_tamlayan_turu_kisi.uyum import parse

MODES = ("P427", "KABA", "EMIR", "COGUL", "BAGLAM")
OPEN, HOLD = "hypothesis", "defer"


def stem(p, cut):
    # Kök türü ve her olayın hedef türü de aynı olmalı.
    lemma, root, events, _ = json.loads(p.key)
    return lemma, root, events[:-cut]


def parallel(v, noun):
    """Ad + çoğul ile aynı gövdeden fiil yapımı + geniş zaman."""
    if (v.final != "VERB" or v.events[-2:] != ("TAM_AOR", "AGR_3_SING") or
            noun.final != "NOUN" or noun.events[-1:] != ("NUMBER_PL",)):
        return False
    if v.events[-3:-2] == ("MAKE",):
        return stem(v,3) == stem(noun,1)
    if v.events[-3:-2] == ("A_MAKE",) and noun.events[-2:] == ("ZERO_NOUN","NUMBER_PL"):
        return stem(v,3) == stem(noun,2)
    return False


def modifier(p):
    if p.plain("DET") or p.plain("NUM") or p.plain("ADJ"):
        return "plain"
    if p.final == "ADJ" and p.events[-1:] == ("PART_AN",):
        return "part_an"
    if (p.final == "ADJ" and p.poss and p.events[-1:] == (p.poss,)
            and p.events[-2:-1] in (("PART_DIK",),("PART_FUT",))):
        return "part_poss"
    return None


def inspect(keys, hits, before, earlier=()):
    """Yüzey, adres, önceki karar ve inceleme etiketi almayan ortak ölçüm."""
    paths = [parse(k) for k in keys]
    neighbors = [parse(k) for k in before]
    adp = [p.key for p in paths if p.plain("ADP")]
    infinitives = [p.key for p in neighbors if p.final == "NOUN" and p.events[-1:] == ("INF_MAK",)]
    common_inf = bool(infinitives) and len(infinitives) == len(neighbors)
    plurals = [p for p in paths if p.final == "NOUN" and p.events[-1:] == ("NUMBER_PL",)]
    modifiers = []
    for p in neighbors:
        kind = modifier(p)
        if kind:
            governors = [k for k in earlier if kind == "part_poss" and p.poss in parse(k).owners]
            modifiers.append(dict(key=p.key, kind=kind, genitive=governors))

    paths_out = []
    kept = {m:[] for m in MODES}
    for key in hits:
        v = parse(key)
        imperative = v.final == "VERB" and v.events[-2:] == ("TAM_IMP","AGR_2_PLUR")
        aorist = v.final == "VERB" and v.events[-2:] == ("TAM_AOR","AGR_3_SING")
        competitors = [n.key for n in plurals if parallel(v,n)]
        weak_imperative = bool(imperative and adp and common_inf)
        weak_plural = bool(competitors and modifiers)
        discount = dict(P427=False, KABA=bool(imperative or (aorist and plurals)),
                        EMIR=weak_imperative, COGUL=weak_plural, BAGLAM=weak_imperative or weak_plural)
        for m in MODES:
            if not discount[m]:
                kept[m].append(key)
        paths_out.append(dict(key=key, imperative=imperative, aorist=aorist, same_stem=competitors,
                              discounted=[m for m in MODES if discount[m]]))
    return dict(adp=adp, infinitives=infinitives, common_inf=common_inf, modifiers=modifiers,
                plurals=[p.key for p in plurals], paths=paths_out, kept=kept,
                evidence={m:bool(kept[m]) for m in MODES}, selected=False)


def states(previous, sites):
    """P427'de açık kalmış bir bağı askıya almak veya aralığı genişletmek mümkün değil."""
    return {m:HOLD if previous == HOLD and any(s["evidence"][m] for s in sites) else OPEN
            for m in MODES}
