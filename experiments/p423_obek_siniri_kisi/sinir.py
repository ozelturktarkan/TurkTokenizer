"""Yalnız eldeki adaylardan özne olasılığı ve öbek sınırı için gözlem üretir."""
from experiments.p422_belirtisiz_tamlama.baglam import parse, keys, Missing

PERSONS = {f"AGR_{n}_{number}" for n in (1, 2, 3) for number in ("SING", "PLUR")}


def predicate(seq, start):
    """Doğrudan yüklem veya tek bir yalın -mAk sonrası bitişik yüklem."""
    result = dict(start=start, route="direct", person=None, paths=[])
    for i in (start, start+1):
        if i >= len(seq):
            return dict(result, reason="cut")
        try:
            readings = keys(seq, i)
        except Missing:
            return dict(result, reason="unavailable")
        if not readings:
            return dict(result, reason="boundary")
        result["paths"].append(dict(index=i, raw=seq[i].raw, keys=list(readings)))
        paths = [parse(k) for k in readings]
        if i == start and all(f == "NOUN" and e[-1:] == ("INF_MAK",) for _, _, e, f in paths):
            result["route"] = "infinitive"
            continue
        if not all(f == "VERB" and e and e[-1] in PERSONS for _, _, e, f in paths):
            return dict(result, reason="nonfinite_or_mixed")
        persons = {e[-1] for _, _, e, _ in paths}
        if len(persons) != 1:
            return dict(result, reason="conflicting")
        return dict(result, reason="consensus", person=next(iter(persons)))
    raise ValueError("Beklenmeyen yüklem sınırı")


def observe(seq, owner, head, witness, info):
    """İndisler sıfır tabanlı. Aralıkların sağ ucu dışarıda kalır."""
    chain, branch = info["chain"], info["parallel"]
    spans = dict(initial=[owner, head+1])
    right = head+1
    if chain:
        right = chain[-1]["index"]+1
        spans["continuation"] = [head+1, right]
    if branch:
        right = branch["pairs"][-1]["right"]+1
        spans["second"] = [branch["bare_position"], right]
    # Yalnız incelenen yalın durumdaki ortak ad yolu özne adayıdır.
    # İyelik kişisi yüklemin özne kişisine aktarılmaz.
    supported = []
    for bare, gen, h in witness:
        _, root, events, final = parse(h)
        if (head == owner+1 and root == final == "NOUN" and
                events == ("POSS_3_SING",) and bare in seq[owner].keys
                and gen in seq[owner].keys and h in seq[head].keys):
            supported.append([bare, gen, h])
    available = (supported and not info["unknown_at"] and all(
        u.ready and u.keys and not u.gap for u in seq[owner:head+1]))
    pred = dict(start=right, reason="scope", route="none", person=None, paths=[])
    structural = None
    if available:
        # Aynı terminal adaylarda hem üçüncü kişi iyeliği hem belirtme aranır.
        structural = False
        if branch:
            last = branch["pairs"][-1]
            a, b = parse(last["left_key"]), parse(last["right_key"])
            structural = (a == b and a[1] == a[3] == "NOUN"
                          and a[2][-2:] == ("POSS_3_SING", "CASE_ACC"))
        pred = predicate(seq, right)
    person = pred["person"]
    if person == "AGR_3_SING":
        agreement = "possible"
    elif person and person.startswith(("AGR_1_", "AGR_2_")):
        agreement = "conflict"
    else:
        agreement = "unknown"
    # Tek başına bir uyumsuzluk morfolojik çözüm seçtirmez.
    joint = "unknown"
    if structural and agreement == "possible":
        joint = "split_possible"
    if structural and agreement == "conflict":
        joint = "split_weaker"
    return dict(spans=spans, witness=supported, predicate=pred, E=structural,
                K=agreement, EK=joint, selected=False)
