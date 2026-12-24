"""P427. Adres, inceleme grubu veya yüzeye dayalı karar almayan bağlam denetimi."""
from experiments.p418_tamlayan_tamlanan.bag import PERSON, THIRD, lower
from experiments.p420_tamlayan_turu_kisi.uyum import parse
from experiments.p426_icin_baglari.ilgec import readings
from .hazirla import WINDOW

MODES = ("COMMON", "SOL", "IKI_YAN", "BIRLIKTE")
OPEN, HOLD = "hypothesis", "defer"


def window(plan, mapping, words, sid, i, j, cache, reserved):
    """İki yönde de ilk erişilemeyen birimde dur. Dizi indisi ile P21 birimi farklı olabilir."""
    reverse = {v: k for k,v in mapping.items()}
    paths, stops = {}, {}

    def take(n, neighbor=None):
        if n not in reverse or f"{sid}/{n}" in reserved:
            return "unmapped_or_reserved"
        u = plan.units[reverse[n]]
        if u.group is None or plan.text[u.start:u.end] != words[n]:
            return "protected_or_split"
        if neighbor is not None:
            a, b = sorted((reverse[n], reverse[neighbor]))
            x, y = plan.units[a], plan.units[b]
            if (x.group != y.group or plan.text[x.end:y.start].strip(" \t")
                    or any(v.kind != "LAYOUT" for v in plan.units[a+1:b])):
                return "boundary"
        entry = cache.get(words[n], {})
        if entry.get("search_complete") is not True or not entry.get("candidate_keys"):
            return "missing_or_incomplete"
        paths[n] = [parse(k) for k in entry["candidate_keys"]]
        return None

    reason = take(i)
    if reason:
        return {}, {"center": [i, reason]}
    for side, step, end in (("left",-1,max(-1,i-4)), ("right",1,min(len(words),j+WINDOW+1))):
        for n in range(i+step, end, step):
            reason = take(n, n-step)
            if reason:
                stops[side] = [n,reason]
                break
    return paths, stops


def nominal(p):
    return p.final in {"NOUN","PROPN"} and p.events[-1:] != ("INF_MAK",) and (
        not p.events or not p.events[-1].startswith("CASE_"))


def modifier(p):
    return p.final in {"DET","ADJ","NUM"} and not any(
        e.startswith(("CASE_","POSS_")) for e in p.events)


def stem(p, size):
    return p.lemma, p.root, p.events[:-size]


def finite(p):
    if p.final != "VERB" or not p.events or not p.events[-1].startswith("AGR_"):
        return False
    chain = p.events[:-1]
    while chain and chain[-1].startswith("COP_"):
        chain = chain[:-1]
    return bool(chain and chain[-1].startswith("TAM_") and
                (chain[-1] != "TAM_IMP" or p.events[-1] == "AGR_2_PLUR"))


def forms(paths):
    # Her iki çözümlemede kök, kök türü ve dış eklerden önceki olaylar aynı olmalı.
    personal, bare, imperatives = [], [], []
    for p in paths:
        if p.final != "NOUN":
            continue
        if p.events[-1:] == ("VN_MA",):
            bare.append(p.key)
            for v in paths:
                if (v.final == "VERB" and v.events[-3:] == ("POLARITY_NEG","TAM_IMP","AGR_2_SING")
                        and stem(p,1) == stem(v,3)):
                    imperatives.append([p.key, v.key])
        if p.events[-2:] == ("VN_MA","POSS_1_SING"):
            for v in paths:
                if (v.final == "VERB" and v.events[-3:] == ("POLARITY_NEG","TAM_AOR","AGR_1_SING")
                        and stem(p,2) == stem(v,3)):
                    personal.append([p.key, v.key])
    return personal, bare, imperatives


def observe(paths, i, j, pairs):
    def at(n):
        return paths.get(n, ())

    roles = readings([p.key for p in at(i)])
    heads = {b for a,b in pairs if a in roles["genitive"]}
    linked = [p for p in at(j) if p.key in heads and p.poss in THIRD]
    left = at(i-1)
    personal, bare, imperatives = forms(left)
    # Kanıtlar eşleşen yollara bağlıdır. Bir olumsuz çekim tek başına ilgeç tanığı olamaz.
    noun = [p for p in left if nominal(p)]
    support = {}
    for a in at(i-2):
        for b in noun:
            if modifier(a):
                support.setdefault("modifier", [a.key,b.key])
            if nominal(a) and b.poss in THIRD:
                support.setdefault("compound", [a.key,b.key])
            if a.plain("CONJ"):
                for c in at(i-3):
                    if not nominal(c):
                        continue
                    parallel = c.events[-1:] == b.events[-1:] == ("VN_MA",)
                    support.setdefault("parallel_ma" if parallel else "coordination", [c.key,a.key,b.key])

    right = {}
    if personal:
        # Sağdaki adıl, soldaki özne kişisiyle uyumlu bir nesne adayıdır.
        for p in at(i+1):
            if (j == i+1 and p.root == p.final == "PRON" and p.events == ("CASE_ACC",)
                    and PERSON.get(lower(p.lemma)) == "POSS_1_SING"):
                right["personal_acc"] = [p.key]
    else:
        for h in linked:
            for p in at(j):
                if (h.events[-1:] == (h.poss,) and p.final == h.final
                        and p.events[-1:] == ("CASE_ACC",) and stem(p,1) == stem(h,1)):
                    right.setdefault("acc", [h.key,p.key])
            if j > i+1:
                for p in at(j-1):
                    if nominal(p):
                        right.setdefault("local_compound", [p.key,h.key])
                    if modifier(p):
                        right.setdefault("local_modifier", [p.key,h.key])

    predicates = []
    for n in range(j+1, j+WINDOW+1):
        matches = [p.key for p in at(n) if finite(p)]
        if matches:
            predicates.append(dict(index=n, keys=matches, total=len(at(n))))
    # İlgeç yalnız aday. Eski kayıtlı ilgi–iyelik çifti olmadan yeni askı yok.
    active = bool(roles["adposition"] and linked)
    supported = bool(personal or support)
    reason = ("no_pair" if not active else "left" if not supported else
              "right" if not right else "predicate" if not predicates else "joint")
    return dict(roles=roles, linked=[p.key for p in linked], active=active, reason=reason,
                left_keys=[p.key for p in left], nominal=[p.key for p in noun],
                personal=personal, bare=bare, imperatives=imperatives, support=support,
                right=right, predicates=predicates, selected=False)


def decisions(info, previous):
    a = info["active"] and bool(info["personal"] or info["support"])
    b = a and bool(info["right"])
    c = b and bool(info["predicates"])
    return {name: HOLD if hit else previous for name, hit in zip(MODES, (False,a,b,c))}
