"""P439. İki koşulda da aynı bağ, aynı tamlayan ve aynı P21 aday çifti kullanılır."""
from experiments.p418_tamlayan_tamlanan.bag import PERSON, THIRD, lower, reading
from experiments.p418_tamlayan_tamlanan.pilot import project
from experiments.p417_baglam_isaretleri_archive.gozlem import _parse
from .hazirla import require

LIVE = {"hypothesis", "supported"}
PERSONAL = set(PERSON.values()) - THIRD


def compatible(left, right, nonfinite_free=False):
    """P418'in kişi eşleşmesi ve gerekiyorsa P419'un fiilimsisiz çift koşulu."""
    aa = [reading(k) for k in sorted(set(left.keys))]
    bb = [reading(k) for k in sorted(set(right.keys))]
    return [(a.key, b.key) for a in aa for b in bb if b.possessive in a.owners
            and not (nonfinite_free and (a.embedded or b.embedded))]


def explicit_pair(g, h):
    """Üçüncü kişi dışındaki dar ek izin. Türetim öncesindeki iyeliği taşıma."""
    lemma, root, seq, final = _parse(g)
    if root != "PRON" or final != "PRON" or seq != ("CASE_GEN",):
        return False
    expected = PERSON.get(lower(lemma))
    if expected not in PERSONAL:
        return False
    _, pos, chain, last = _parse(h)
    return (pos == last == "NOUN" and chain in ((expected,), ("NUMBER_PL", expected))
            and reading(h).possessive == expected)


def compare(a, b, pairs, state, rules, baseline=None):
    """Kapalı bağı açmaz. Başın tek başına geçmesi, çiftin geçmesi sayılmaz."""
    out = dict(state=state, active=False, reason=None, signals=[], pairs=[], old=[], new=[],
               old_people=[], new_people=[], applied=False)
    if a.position in rules.controls or b.position in rules.controls:
        out["reason"] = "control"
    elif not a.complete or not b.complete:
        out["reason"] = "incomplete"
    elif not a.keys or not b.keys:
        out["reason"] = "no_candidates"
    elif state not in LIVE:
        out["reason"] = "link_closed"
    elif not pairs:
        out["reason"] = "no_pair"
    if out["reason"]:
        return out
    pool = sorted(set(map(tuple, pairs)))
    require(set(pool) <= set(compatible(a, b)), "Aday çifti eşleşmiyor")
    edge = dict(state=state, owner=a.position, head=b.position, support_pairs=pool)
    ref = project(edge, {a.position:a, b.position:b}, rules)
    if baseline is not None:
        for role in ("owner", "head"):
            for k in ("branches", "status", "reasons", "signals"):
                require(ref[role][k] == baseline[role][k], ("P421", a.position, role, k))
            require(set(ref[role]["joint_compatible"]) == set(baseline[role]["joint_compatible"]),
                    ("P421 adayları", a.position))
    left = set(ref["owner"]["joint_compatible"])
    head = ref["head"]
    old = {(g,h) for g,h in pool if g in left and h in head["joint_compatible"]}
    new = old.copy()
    before_person = old.copy()
    active = "K04.2" in head["branches"]
    if active:
        require(set(head["branches"]) == {"K03.2", "K04.2"}, "Başka dal değişemez")
        # Sadece K04.2'nin kişi kapsamını gevşet. K03.2 ile sol uç aynen korunur.
        base = rules.review(b.position, b.keys, [s for s in head["signals"] if s != "dis_hal_yok"])
        require([r["code"] for r in base["branches"]] == ["K03.2"], "K03.2")
        before_person = {(g,h) for g,h in pool if g in left and h in base["compatible"]}
        require(old <= before_person, "K03.2 ve K04.2 kesişimi")
        new.update((g,h) for g,h in before_person if explicit_pair(g,h))
    for name, group in (("old",old), ("new",new)):
        out[name] = [list(v) for v in sorted(group)]
        out[name+"_people"] = sorted({reading(h).possessive for _,h in group})
    out.update(active=active, signals=head["signals"], pairs=[list(v) for v in pool],
               before_person=[list(v) for v in sorted(before_person)],
               old_status=head["status"], old_reasons=head["reasons"],
               reason="k04_2" if active else "not_triggered")
    return out
