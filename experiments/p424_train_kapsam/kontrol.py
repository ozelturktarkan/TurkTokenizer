"""BASLAT.cmd sırasında çalıştırılan yapısal ve toplama sınamaları."""
import json

from experiments.p422_belirtisiz_tamlama.kontrol import tests as controls_422
from experiments.p423_obek_siniri_kisi.kontrol import tests as controls_423
from .hazirla import require
from .tarama import sentence
from .sayim import Count, stages


def key(lemma, *events, tag="NOUN"):
    return json.dumps([lemma, tag, [[e, "-"] for e in events], tag], ensure_ascii=False)


def tests():
    done = ["422/"+n for n in controls_422()] + ["423/"+n for n in controls_423()]

    def check(name, ok):
        require(ok, name)
        done.append("424/"+name)

    keys = {"evin": [key("evin"), key("ev", "CASE_GEN")],
            "kapısı": [key("kapı", "POSS_3_SING")],
            "açıldı": [key("aç", "TAM_PAST", "AGR_3_SING", tag="VERB")],
            "erişimini": [key("erişim", "POSS_3_SING", "CASE_ACC")],
            "veya": [key("veya", tag="CONJ")], "nesne": [key("nesne")],
            "denetleyin": [key("denetle", "TAM_IMP", "AGR_2_PLUR", tag="VERB")]}
    cache = {w: dict(candidate_keys=v, search_complete=True) for w, v in keys.items()}
    basic = ["evin", "kapısı", "açıldı"]
    row = sentence("p", "d", basic, cache, set())
    item, = row["local"]
    edge, = row["edges"]
    check("scope", edge["tk"] == "defer" and edge["zed"] == edge["ek"] == "hypothesis")
    check("no_parallel", stages(item, edge)[1] == "no_parallel")
    check("control", not sentence("p", "d", basic, cache, {"p/1"})["local"])
    check("no_cache", not sentence("p", "d", basic, {}, set())["edges"])
    check("supported", sentence("p", "d", basic,
          dict(cache, evin=dict(search_complete=True, candidate_keys=keys["evin"][1:])),
          set())["edges"][0]["ek"] == "supported")
    # Yapay biçim dizisi. Engelli bir çiftin sağında işaret ölçülebilmelidir.
    row2 = sentence("q", "e", basic[:2] + ["erişimini", "veya", "nesne", "erişimini", "denetleyin"],
                    cache, set())
    candidate, = row2["local"]
    target, = [r for r in row2["edges"] if r["j"] == 1]
    check("diagnostic_only", candidate["observation"]["EK"] == "split_weaker"
          and "coordination" in target["remaining"] and target["ek"] == "blocked"
          and stages(candidate, target)[1] == "blocked")
    check("hypothetical_delta", stages(dict(candidate, eligible=True),
          dict(rf="hypothesis", zed="hypothesis", ek="defer"))[1] == "changed")
    c = Count()
    c.add(row, item)
    c.add(dict(row, sid="r", document="e"), item)
    totals = c.summary()
    check("duplicate", totals["n"] == totals["documents"] == totals["sentences"] == 2 and
          totals["unique"] == totals["contents"] == totals["gen"] == 1)
    check("zero", Count().summary()["n"] == 0)
    return done
