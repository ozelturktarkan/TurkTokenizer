"""Yalnız BASLAT.cmd koşusunda çağrılan küçük yapısal sınamalar."""
import json

from .hazirla import require
from .baglam import Unit, inspect, decide, MODES


def word(lemma, *events, tag="NOUN"):
    key = json.dumps([lemma, tag, [[x, "-"] for x in events], tag], ensure_ascii=False)
    return Unit(lemma, (key,))


def tests():
    done = []

    def check(name, value):
        require(value, name)
        done.append(name)

    p = "POSS_3_SING"
    a, b, x = word("a"), word("b"), word("c")
    z = word("z", p, "CASE_ACC")
    conj = word("v", tag="CONJ")
    third = word("b", p)
    verb = word("f", "TAM_PAST", "AGR_3_SING", tag="VERB")
    left, right = [b, z], [x, third, z]
    op, cl = Unit("(", ()), Unit(")", ())
    old = dict(state="defer", reasons=["bare_compound"])

    def context(tail):
        return inspect([a, word("h", p)] + tail, 1)

    def states(tail):
        return tuple(decide(old, context(tail))[m] for m in MODES)

    d, h = "defer", "hypothesis"
    check("finite_is_not_proof", states([verb]) == (d, h, h, h, h))
    check("chain_only", states(left+[verb]) == (d, h, d, h, h))
    check("short_repeat", states([z, conj, x, z]) == (d, h, d, d, h))
    check("shift", states(left+[conj]+right) == (d, h, d, d, d))
    check("optional_note", states(left+[op, a, cl, conj]+right) == (d, h, d, d, d))
    check("no_shift", states(left+[conj, x, b, z]) == (d, h, d, d, h))
    check("no_skipping", not context(left+[verb, conj]+right)["parallel"])
    check("same_lemma", not context(left+[conj, x, word("q", p), z])["parallel"])
    check("same_case", not context([z, conj, x, word("z", p, "CASE_DAT")])["parallel"])
    check("same_person", not context([z, conj, x, word("z", "POSS_3_PLUR", "CASE_ACC")])["parallel"])
    check("no_join", not context(left+right)["parallel"])
    check("no_bare", not context([z, conj, third, z])["parallel"])
    check("no_bridge", context(left+[op, a, conj]+right)["signal"] == "unknown")
    check("alignment", states([Unit("z", z.keys, False)]) == (d, h, d, d, d))
    check("reserved", context([Unit("z", z.keys, True, "control")])["signal"] == "unknown")
    split = Unit("z", word("z", p).keys + word("z", "CASE_ACC").keys)
    check("same_key", not context([split])["chain"])
    for name, state, reasons in [("prior_block", "blocked", ["clause"]),
                                 ("other", d, ["personal_subject"]),
                                 ("joint", d, ["bare_compound", "other"]),
                                 ("preserve", h, [])]:
        check(name, set(decide(dict(state=state, reasons=reasons), None).values()) == {state})
    return done
