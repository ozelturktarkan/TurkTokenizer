"""P443 · Aynı aday yolunda kişi uyumu. Girdi yalnız sıralı ve eksiksiz aday kümeleri."""
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from experiments.p418_tamlayan_tamlanan.bag import reading, PERSON, THIRD, lower

MODES=("direct","plain","emphasis","full")
LABELS=("Bitişik ad","Niteleyici veya iç ad","Pekiştirme olasılığı","Nesne ve sıfat-fiil")
NOM={"NOUN","PROPN"}


def governor(k):
    lemma,start,events,end=_parse(k)
    if start==end=="PRON" and events==("CASE_GEN",):
        p=PERSON.get(lower(lemma))
        if p and p not in THIRD:
            return p
    return None


def noun_owner(k):
    _,start,events,end=_parse(k)
    return start==end=="NOUN" and events[-1:]==("CASE_GEN",)


def role(keys):
    """Bir ara sözcüğün alternatifleri. Emir olasılığını sessizce yok sayma."""
    bare_pron=set()
    third_pron=set()
    flags=set()
    for k in keys:
        lemma,start,events,end=_parse(k)
        if end in ("CONJ","ADP","INTJ"):
            flags.add("border")
        if end=="VERB":
            flags.add("imperative" if events[-2:]==("TAM_IMP","AGR_2_SING") else "finite")
        if not events and end in NOM:
            flags.add("bare")
        if not events and end in ("ADJ","DET","NUM"):
            flags.add("modifier")
        if start==end=="PRON":
            if not events:
                bare_pron.add(lemma)
            if events==("POSS_3_SING",):
                third_pron.add(lemma)
            if events in (("CASE_ACC",),("POSS_3_SING","CASE_ACC")):
                flags.add("object")
    if bare_pron & third_pron:
        flags.add("emphasis")
    return flags


def route(gaps):
    if not gaps:
        return "direct"
    if any({"border","finite"} & f for f in gaps):
        return None
    if all(f & {"modifier","bare"} and "imperative" not in f for f in gaps):
        return "plain"
    # Yalın zamirle aynı kökün 3. tekil okuması birlikte olmalı. Devamında
    # yalnız niteleyici tanığı varsa emirle eşsesli bir okumaya da izin ver.
    if ("emphasis" in gaps[0] and "imperative" not in gaps[0]
            and all("modifier" in f for f in gaps[1:])):
        return "emphasis"
    return None


def participle(key):
    _,_,events,end=_parse(key)
    return (end in {"ADJ","NOUN"} and len(events)>=2 and events[-1].startswith("POSS_")
            and (events[-2] in {"PART_DIK","PART_FUT"} or
                 events[-3:-1] in (("PART_DIK","ZERO_NOUN"),("PART_FUT","ZERO_NOUN"))))


def analyze(sequence):
    """Ofset 0 tamlayandır. İlk, en yakın veya en uzak aday otomatik seçilmez."""
    info=dict(modes={m:[] for m in MODES},owners={},rivals=[],roles=[],evidence=[],
              status="incomplete",applied=False)
    if len(sequence)<2 or any(not keys for keys in sequence):
        return info
    keys=[sorted(set(v)) for v in sequence]
    owners={k:governor(k) for k in keys[0] if governor(k)}
    rivals=[k for k in keys[0] if noun_owner(k)]
    features=[role(v) for v in keys]
    info.update(owners=owners,roles=[sorted(f) for f in features],status="uncertain_owner")
    if len(set(owners.values()))!=1:
        return info
    info["status"]="observed"
    for j in range(1,len(keys)):
        gaps=features[1:j]
        path=route(gaps)
        # Nesne araya girdiyse, başın hemen sağında yalın ad tanığı da ara.
        relative=(j==2 and "object" in features[1]
                  and not (features[1] & {"finite","imperative","border"})
                  and j+1<len(keys) and "bare" in features[j+1]
                  and not (features[j+1] & {"finite","imperative","border"}))
        for right in keys[j]:
            h=reading(right)
            if h.possessive in THIRD:
                info["rivals"].extend([[j,l,right] for l in rivals])
            for left,person in owners.items():
                if h.possessive!=person:
                    continue
                via=None
                if h.final in NOM and not h.embedded:
                    via=path
                elif relative and participle(right):
                    via="full"
                item=[j,left,right]
                info["evidence"].append(dict(pair=item,via=via,embedded=h.embedded))
                if via:
                    for mode in MODES[MODES.index(via):]:
                        info["modes"][mode].append(item)
    return info
