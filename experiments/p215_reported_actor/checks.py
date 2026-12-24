"""Exercise only invented sentences and in-memory paths during preparation."""
import io
import json
from types import SimpleNamespace
from unittest.mock import patch

from experiments.p208_context_signals.signals import view
from . import pilot
from .rules import decide


def check():
    def key(root, events):
        return json.dumps([root, "PROPN", [[e, "-"] for e in events], "PROPN"], ensure_ascii=False,
                          separators=(",", ":"))
    gen = key("kaya", ["CASE_GEN"])
    possessive = key("kaya", ["POSS_2_SING"])
    paths = {gen:[[101, 201]], possessive:[[101, 202]]}
    witness = dict(first="ece", surname="çetin", document="donor")
    no = pilot.ABSTAIN
    def decision(right=("dediği", "gibi"), left=("Ece",), word="kayanın", source=witness,
                 proper=paths, complete=True, previous=no):
        return decide(previous, word, left, right, "target", source, proper, complete)
    assert decision()["current"] == ["PROPN", [gen]]
    assert decision(source=None)["actor"] is None
    assert decision(source=dict(witness, document="target"))["actor"] is None
    assert decision(source=dict(witness, surname="kaya"))["actor"] is None
    assert decision(source=dict(witness, first="ayşe"))["actor"] is None
    for right in (("dedi", "gibi"), ("dediği", ",", "gibi"), ("hatalarıyla", "oynadık")):
        assert decision(right=right)["actor"] is None
    assert decision(word="kayaya")["actor"] is None
    negative = decision(("ve", "usta", "ile", "konuştum", "."), ("Ben", "Ece"), word="kaya")
    assert negative["witness_used"] and negative["actor"] is None and negative["current"] == no
    assert decision(previous=["NOUN", ["saved"]])["current"] == ["NOUN", ["saved"]]
    for variants in ({}, {possessive:[[101, 202]]}, {gen:[[101,201], [103,201]]},
                     {gen:[[101,201]], key("kay", ["CASE_GEN"]):[[102,201]]}):
        item = decision(proper=variants)
        assert item["predicate"] == "dediği" and item["current"] == no
    assert decision(complete=False)["current"] == no

    text = "Ece Kaya’nın dediği gibi döndüm."
    row = dict(text=text, start=4, end=12, document="target", sentence="S", reference=gen, expected_actor="dediği")
    assert view(text, 4, 12, "kayanın")[1][:2] == ("dediği", "gibi")
    fake = SimpleNamespace()
    def project(reference, original):
        with patch.object(pilot, "inventory", side_effect=[(paths, True), (original, True)]):
            return pilot.focus(dict(row, reference=reference), witness, fake, {}, set())
    assert project(gen, paths)["exact_physical"]
    assert not project(gen, {gen:[[999, 201]]})["exact_physical"]
    wrong_gold = project(possessive, paths)
    assert not wrong_gold["exact_physical"] and wrong_gold["decision"]["current"] == ["PROPN", [gen]]
    old = dict(row, word="kayanın", current=no, proper_ids={}, physical_correct=False, token=1)
    cfg = {"kayanın":{"inventory":{"proper":paths}}}
    counts = pilot.regression([old], cfg, witness, io.StringIO())
    assert counts["rows"] == counts["new_actor_links"] == 1 and counts["unchanged"] == 0
