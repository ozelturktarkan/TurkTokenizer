"""Kullanıcı koşusunun başında çalışacak yapay anahtarlarla sözleşme sınamaları."""
import json
from types import SimpleNamespace

from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import Word, connect, LEFT, RIGHT, stream_from_plan
from .hazirla import BASE, read, require
from .pilot import project


def key(lemma, *events, pos="NOUN", final=None):
    return json.dumps([lemma, pos, [[e, "-"] for e in events], final or pos],
                      ensure_ascii=False, separators=(",", ":"))


def tests():
    rules = Rules()
    checks = []
    def check(ok, message):
        require(ok, "Sınama · " + message)
        checks.append(message)
    def word(i, *keys, raw="örnek", complete=True):
        return Word(f"sentetik/{i}", raw, keys, complete)
    def links(*words):
        return connect(words, rules.controls)[0]
    owner = word(0, key("demet", "CASE_GEN"))
    marked = key("renk", "POSS_3_SING")
    head = word(2, marked)
    adj = word(1, key("soluk", pos="ADJ"))
    words = {w.position: w for w in (owner, adj, head)}
    edge, = links(owner, adj, head)
    check(edge["state"] == "supported" and edge["evidence"] == {
        owner.position: list(LEFT), head.position: list(RIGHT)}, "tek bağ iki uç")
    check(set(LEFT + RIGHT) == set(read(BASE[417] / "siradaki.json")["proposed_links"]),
          "P417 dört işaret")
    p = project(edge, words, rules)
    check(p["owner"]["branches"] == ["K03.1"] and p["head"]["branches"] == ["K03.2", "K04.2"],
          "yalın iyelik")
    plural = word(0, key("demet", "NUMBER_PL", "CASE_GEN"))
    acc = word(2, key("renk", "POSS_3_SING", "CASE_ACC"))
    e, = links(plural, acc)
    r = project(e, {w.position: w for w in (plural, acc)}, rules)
    check(r["owner"]["branches"] == ["K03.1", "K05.4"] and r["head"]["branches"] == ["K03.2"],
          "çoğul ilgi ve dış belirtme")
    check(not links(head, owner), "ters sıra")
    check(not links(owner, word(3, key("renk", "CASE_ACC"))), "belirtme tek başına")
    check(not links(owner, word(2, key("renk", "POSS_1_SING"))), "kişi uyuşmazlığı")
    check(bool(links(word(0, key("ben", "CASE_GEN", pos="PRON")),
                     word(2, key("renk", "POSS_1_SING")))), "zamir uyumu")
    check(not links(owner, word(1, key("ev", "POSS_3_SING", "DERIV_WITH", final="ADJ"))),
          "türetim öncesi iyelik")
    alt = word(2, marked, key("renk", "CASE_ACC"))
    hypoth, = links(owner, alt)
    check(hypoth["state"] == "hypothesis" and not hypoth["evidence"], "rakip belirtme")
    check(links(owner, word(2, *reversed(alt.keys), marked)) == [hypoth], "sıra ve tekrar")
    check(not links(owner, None, head), "kesin sınır")
    check(not links(owner, word(1, key("x"), complete=False), head), "eksik arama")
    check(not links(owner, word(1), head), "boş aday kümesi")
    check(not links(owner, word(1, key("bak", pos="VERB")), head), "çekimli yüklem")
    check(not links(owner, word(1, key("ve", pos="CONJ"), raw="ve"), head), "eşgüdüm")
    more = word(3, key("çizgi", "POSS_3_SING"))
    edges = links(owner, head, more)
    check(len(edges) == 2 and all("multiple_heads" in e["scope"] for e in edges), "iki baş")
    edges = links(owner, word(1, key("defter", "CASE_GEN")), head)
    check(len(edges) == 2 and all("multiple_owners" in e["scope"] for e in edges), "iki tamlayan")
    chain = word(1, key("kapak", "POSS_3_SING", "CASE_GEN"))
    edges = links(owner, chain, head)
    check(len(edges) == 3 and all(e["state"] == "blocked" for e in edges), "iç içe bağ")
    part = word(1, key("yaz", "PART_DIK", "POSS_3_SING", pos="VERB", final="ADJ"))
    check(links(owner, part)[0]["state"] == "blocked", "yan cümle")
    for group in ("yazim", "aday_eksigi"):
        pos = next(k for k, v in rules.controls.items() if v == group)
        control = Word(pos, "örnek", owner.keys, True)
        check(not links(control, head) and not links(owner, control, head), group)
    for gap in ("\n", "\t"):
        plan = SimpleNamespace(text="a" + gap + "b", units=[
            SimpleNamespace(start=i, end=i+1, group=0, kind=kind)
            for i, kind in enumerate(("WORD", "LAYOUT", "WORD"))])
        cache = {k: dict(search_complete=True, candidate_keys=w.keys)
                 for k, w in (("a", owner), ("b", head))}
        stream = stream_from_plan(plan, {0: 0, 2: 2}, "sentetik", cache)
        check(bool(links(*stream)) == (gap == "\t"), "yerleşim " + repr(gap))
    return checks
