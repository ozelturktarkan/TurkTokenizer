"""P418 çiftlerinden iki kapsam uyarısını inceleyen salt okunur bileşen."""
from experiments.p418_tamlayan_tamlanan.bag import reading

MODES = ("P418", "R", "F", "RF")
HARD_RIVAL = {"inner_role", "opaque_gap"}


def blocked_rivals(edge, peers):
    """Yalnız aynı tamlayanın bağımsız iki engeli olan diğer başları."""
    rivals = [p for p in peers if p["owner"] == edge["owner"] and p["head"] != edge["head"]]
    if not rivals or HARD_RIVAL.intersection(edge["scope"]):
        return []
    if all(HARD_RIVAL.issubset(p["scope"]) for p in rivals):
        return sorted(p["head"] for p in rivals)
    return []


def witnesses(edge, words):
    """İki uç aynı kayıtlı çiftten gelmeli. Aradaki her sözcük görevine uymalı."""
    pairs = []
    for a, b in edge["support_pairs"]:
        left, right = reading(a), reading(b)
        if (a in words[edge["owner"]].keys and b in words[edge["head"]].keys
                and not left.embedded and not right.embedded and right.possessive in left.owners):
            pairs.append([a, b])
    if not pairs:
        return [], {}, "no_joint_reading"
    bridge = {}
    # Sondan geriye doğru, zarf için hemen sağda sıfat, sayı veya belirleyici ara.
    # Zarf zincirini kabul etme. Anahtar sırası kanıt değeri taşımaz.
    next_simple = False
    for pos in reversed(edge["between"]):
        paths = [reading(k) for k in sorted(set(words[pos].keys))]
        simple = [p.key for p in paths if not p.embedded and p.modifier == "simple"]
        adv = [p.key for p in paths if not p.embedded and p.final == "ADV" and p.modifier == "compound"]
        if simple:
            bridge[pos] = simple
        elif next_simple and adv:
            bridge[pos] = adv
        else:
            return [], {}, "no_modifier:" + pos
        next_simple = bool(simple)
    return sorted(pairs), bridge, None


def assess(edge, peers, words, controls):
    """Etiket, hedef listesi, model puanı ve arşiv tercihi kullanmaz."""
    positions = [edge["owner"], *edge["between"], edge["head"]]
    if any(p in controls or p not in words or words[p].complete is not True or not words[p].keys
           for p in positions):
        raise ValueError("Kapsamı doğrulanmamış P418 çifti")
    scope = set(edge["scope"])
    rivals = blocked_rivals(edge, peers) if "multiple_heads" in scope else []
    pairs, bridge, reason = [], {}, None
    if "clause" in scope:
        pairs, bridge, reason = witnesses(edge, words)
    modes = {}
    for code in MODES:
        remaining = scope.copy()
        if code in ("R", "RF") and rivals:
            remaining.remove("multiple_heads")
        if code in ("F", "RF") and pairs:
            remaining.remove("clause")
        # Bir kapsam engelinin kalkması kesin kanıt üretmez.
        state = edge["state"]
        if state == "blocked" and scope and not remaining:
            state = "hypothesis"
        modes[code] = dict(state=state, remaining=sorted(remaining), lifted=sorted(scope - remaining))
    return dict(owner=edge["owner"], head=edge["head"], between=edge["between"],
                weak=edge["weak"], modes=modes, rivals=rivals,
                joint_nonfinite_free=pairs, modifier_keys=bridge, witness_gap=reason,
                evidence={}, applied=False)
