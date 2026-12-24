"""Yapısal sınamalar. Yalnız kullanıcı başlattığında çalışır."""
import json

from experiments.p418_tamlayan_tamlanan.bag import Word
from experiments.p424_train_kapsam.kontrol import tests as old_tests
from .hazirla import require
from .esgudum import classify, exclusions, margins
from .incele import stats, clean


def key(lemma, *events, kind="NOUN"):
    return json.dumps([lemma, kind, [[x, "-"] for x in events], kind])


def fixture(forms, pairs):
    stream = [Word(f"t/{i}", json.loads(keys[0])[0], tuple(keys), True) if keys else None
              for i, keys in enumerate(forms)]
    index = {f"t/{i}": i for i in range(len(forms))}
    markers, sides = margins(stream, index, set())
    words = {i: stream[i] for i in sides}
    pool = {}
    for i, j in pairs:
        pool[i,j] = dict(i=i, j=j, pairs=[[forms[i][0], forms[j][0]]],
                         trial=dict(tk="hypothesis", ek="hypothesis"), rivals=[])
    for item in pool.values():
        item.update(classify(item, pool.values(), markers, sides, words))
    return pool


def tests():
    done = old_tests()

    def check(name, status):
        require(status, name)
        done.append("425/"+name)

    g = [key("ev", "CASE_GEN")]
    h = [key("kapı", "POSS_3_SING")]
    j = [key("ve", kind="CONJ")]
    x = [key("oda", "CASE_GEN")]
    y = [key("pencere", "POSS_3_SING")]
    adj = [key("geniş", kind="ADJ")]
    dat = [key("park", "CASE_DAT")]
    alt = [key("ev", "POSS_3_SING", "CASE_ACC")]
    pair = [(0, 1), (3, 4)]
    pool = fixture([g, h, j, x, y], pair)
    a, b = pool.values()
    check("independent", a["category"] == b["category"] == "parallel"
          and all(not exclusions(v, pool) for v in pool.values()))
    b["trial"]["tk"] = "defer"
    check("peer_later", "partner" in exclusions(a, pool))
    b["trial"]["tk"] = "hypothesis"
    b["rivals"] = ["t/7"]
    check("peer_rival", "partner" in exclusions(a, pool) and "rival" in exclusions(b, pool))
    check("same_head", fixture([g, j, x, y], [(2, 3)])[2,3]["category"] == "shared_head")
    check("same_owner", fixture([g, h, j, y], [(0, 1)])[0,1]["category"] == "shared_owner")
    check("case", fixture([g, h, j, x, alt], pair)[0,1]["category"] == "unknown")
    check("person", fixture([g, h, j, [key("oda", "POSS_1_SING")]], [(0,1)])[0,1]["category"] == "unknown")
    check("overlap", fixture([g, h, j, x+y, y], pair)[0,1]["category"] == "conflict")
    check("external_adj", fixture([g, h, adj, j, adj], [(0,1)])[0,1]["category"] == "external")
    check("external_dat", fixture([dat, j, dat, g, h], [(3,4)])[3,4]["category"] == "external")
    check("distance", fixture([g, h, adj, j, dat], [(0,1)])[0,1]["category"] == "unknown")
    check("hard_boundary", fixture([g, h, j, None, y], [(0,1)])[0,1]["category"] == "unknown")
    pool = fixture([g, h, adj, j+[key("ve", kind="ADV")], adj], [(0,1)])
    check("mixed", "marker" in exclusions(pool[0,1], pool))
    pool = fixture([g, j, x, h, j, y], [(2,3)])
    check("both", pool[2,3]["direction"] == "both" and "two_sides" in exclusions(pool[2,3], pool))
    check("tsv", clean("=2+2").startswith("'") and stats([])["n"] == 0)
    return done
