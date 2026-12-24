"""BASLAT.cmd içinde çalışan sınır ve kişi kontrolleri."""
import json

from experiments.p422_belirtisiz_tamlama.baglam import Unit, inspect, local
from .hazirla import require
from .sinir import observe


def key(root, *events, tag="NOUN"):
    return json.dumps([root, tag, [[e, "-"] for e in events], tag], ensure_ascii=False)


def tests():
    checked = []

    def check(name, ok):
        require(ok, name)
        checked.append(name)

    a = Unit("ad", (key("ad"), key("a", "CASE_GEN")))
    h = Unit("b", (key("b", "POSS_3_SING"),))
    c = Unit("c", (key("c", "POSS_3_SING", "CASE_ACC"),))
    d = Unit("d", (key("d"),))
    conj = Unit("v", (key("v", tag="CONJ"),))
    inf = Unit("m", (json.dumps(["m", "VERB", [["INF_MAK", "NOUN"]], "NOUN"]),))
    f = Unit("f", (key("f", "AGR_2_PLUR", tag="VERB"),))
    g = Unit("g", (key("g", "AGR_3_SING", tag="VERB"),))
    base = [a, h, c, conj, d, c]

    def example(tail, prefix=base):
        seq = prefix + tail
        return observe(seq, 0, 1, local(seq, 0), inspect(seq, 1))

    direct = example([f])
    check("parallel_acc", direct["E"] and direct["EK"] == "split_weaker")
    check("positions", direct["spans"] == dict(initial=[0, 2], continuation=[2, 3], second=[4, 6])
          and direct["predicate"]["start"] == 6)
    check("finite_third", example([g])["EK"] == "split_possible")
    check("third_ambiguous", example([g])["selected"] is False)
    check("inf_cut", example([inf])["predicate"]["reason"] == "cut")
    check("inf_finite", example([inf, f])["K"] == "conflict" and
          example([inf, g])["K"] == "possible")
    check("two_inf", example([inf, inf, f])["K"] == "unknown")
    check("no_crossing", example([inf, Unit(",", ()), f])["predicate"]["reason"] == "boundary")
    check("immediate_only", example([d, f])["K"] == "unknown")
    check("stop_first", example([g, f])["K"] == "possible")
    check("agreement_only", example([f], [a, h, c])["EK"] == "unknown")
    check("no_parallel", example([g], [a, h])["E"] is False)
    check("no_person", example([])["EK"] == "unknown")
    check("multi_person", example([Unit("u", f.keys+g.keys)])["predicate"]["reason"] == "conflicting")
    check("mixed", example([Unit("u", f.keys+c.keys)])["K"] == "unknown")
    check("multiple_paths", example([Unit("u", f.keys+(
          key("u", "AGR_2_PLUR", tag="VERB"),))])["K"] == "conflict")
    check("blocked", example([Unit("u", f.keys, True, "control")])["K"] == "unknown")
    check("missing", example([Unit("u", f.keys, False)])["K"] == "unknown")
    check("not_plural", example([Unit("u", (key("u", "AGR_3_PLUR", tag="VERB"),))])["K"] == "unknown")
    dat = Unit("t", (key("t", "POSS_3_SING", "CASE_DAT"),))
    check("not_acc", example([f], [a, h, dat, conj, d, dat])["E"] is False)
    check("local_scope", example([f], [d, h, c, conj, d, c])["EK"] == "unknown")
    return checked
