"""Koşu öncesi yapay anahtarlarla kapsam ve çekimserlik kontrolleri."""
from copy import deepcopy

from experiments.p418_tamlayan_tamlanan.kontrol import key
from experiments.p418_tamlayan_tamlanan.bag import Word
from .hazirla import require
from .kapsam import assess


def tests():
    passed = []

    def test(ok, label):
        require(ok, label)
        passed.append(label)

    gen = key("renk", "CASE_GEN")
    poss = key("ton", "POSS_3_SING")
    part = key("gel", "PART_DIK", "CASE_GEN", pos="VERB", final="NOUN")
    adj = key("açık", pos="ADJ")
    alt = key("bak", "PART_AN", pos="VERB", final="ADJ")
    def word(p, *keys):
        return Word(p, "örnek", keys, True)
    words = {"a": word("a", gen, part), "b": word("b", adj, alt), "c": word("c", poss)}
    def edge(*scope):
        return dict(owner="a", head="c", between=["b"], scope=list(scope),
                    support_pairs=[[gen, poss], [part, poss]], weak=["right_alternative"],
                    state="blocked" if scope else "hypothesis")
    dead = dict(owner="a", head="d", scope=["multiple_heads", "inner_role", "opaque_gap"])
    other = dict(owner="a", head="e", scope=["multiple_heads", "inner_role"])
    def inspect(e, *others, data=None, held=()):
        return assess(e, [e, *others], words if data is None else data, held)
    def opened(row):
        return {k for k, r in row["modes"].items() if r["state"] == "hypothesis"}

    rival = edge("multiple_heads")
    test(opened(inspect(rival, dead)) == {"R", "RF"}, "İki bağımsız kapsam engeli")
    test(not opened(inspect(rival, dead, other)), "Bir rakip hâlâ açık")
    test(not opened(inspect(rival, other)), "Tek uyarı yetmez")
    test(not opened(inspect(rival)), "Eksik rakip lehine yorumlanmaz")
    test(not opened(inspect(rival, dict(dead, owner="x"))), "İlgisiz tamlayan")
    mixed = edge("clause")
    r = inspect(mixed)
    test(opened(r) == {"F", "RF"} and r["joint_nonfinite_free"] == [[gen, poss]], "Aynı çiftte uyum")
    test(r["modifier_keys"]["b"] == [adj], "Sıfat tanığı")
    test(not opened(inspect(mixed, data=dict(words, b=word("b", alt)))), "Tek fiilimsi yolu")
    test(not opened(inspect(dict(mixed, support_pairs=[[part, poss]]))), "İlişkisiz anahtar kullanma")
    pron = key("ton", "POSS_1_SING")
    test(not opened(inspect(dict(mixed, support_pairs=[[gen, pron]]),
                            data=dict(words, c=word("c", pron)))), "Uyumsuz kişi")
    adv = word("z", key("pek", pos="ADV"))
    test(opened(inspect(dict(mixed, between=["z", "b"]), data=dict(words, z=adv))) == {"F", "RF"},
         "Zarfı izleyen sıfat")
    test(not opened(inspect(dict(mixed, between=["b", "z"]), data=dict(words, z=adv))),
         "Sonda kalan zarf")
    together = edge("multiple_heads", "clause")
    before = deepcopy(together)
    both = inspect(together, dead)
    test(opened(both) == {"RF"} and not both["evidence"] and not both["applied"], "İki müdahale")
    test(together == before, "Önceki kayıt korunur")
    for guard in ("multiple_owners", "overlap", "inner_role", "opaque_gap", "chain", "coordination", "no_keys"):
        test(not opened(inspect(edge("multiple_heads", "clause", guard), dead)), guard)
    test(len(opened(inspect(edge()))) == 4, "Önceki varsayımın korunması")
    for label, data, held in [("kontrol", words, {"a"}), ("boş", dict(words, b=word("b")), set()),
                              ("eksik", dict(words, a=Word("a", "x", (gen,), False)), set())]:
        try:
            inspect(mixed, data=data, held=held)
        except ValueError:
            passed.append(label)
        else:
            raise ValueError(label)
    return passed
