"""Preparation checks with invented observations and real A1 paths, without scoring DEV."""
from types import SimpleNamespace

from a23.runtime import BoundGate
from codec_p21 import Tokenizer
from experiments.p184_compound_gate import model
from experiments.p184_compound_gate.pilot import cohort, plan_and_verify
from typed_candidates_p21 import Analyzer


def check():
    focus = cohort()
    plan_and_verify()
    analyzer, codec = Analyzer(), Tokenizer()
    # These votes are fixtures, separate from the TRAIN evidence read by the run.
    toy = {"yol": {"plan": {"linked": 1, "other": 0}, "harita": {"linked": 1, "other": 1}},
           "ders": {"kitap": {"linked": 1, "other": 0}}, "çocuğun": {"kitap": {"linked": 1, "other": 0}}}
    e = model.Evidence(analyzer, codec, toy)
    words = ("yol", "planı")
    paths = analyzer.candidates(words[1])["paths"]
    p = next(p for p in paths if model.pair(p["key"]) and model.pair(p["key"])[0] == p["key"])
    keys = model.pair(p["key"])
    d = dict(path=p, known_name_ambiguity={"veto": False}, context_evidence={"present": True})
    new = e.attach(words, 1, d)
    assert model.MARK in new and model.MARK not in d and new["path"] is d["path"]
    assert new[model.MARK]["suffix_id"] == e.obs.ids(words[1], keys)[0]
    assert e.attach(("yol", ",", words[1]), 2, d) is d
    acc = dict(d, path=next(other for other in paths if other["key"] == keys[1]))
    assert e.attach(words, 1, acc) is acc
    assert e.channel(("yol", "haritası"), 1, "harita") is None
    assert e.channel(("çocuğun", "kitabı", "okuması"), 1, "kitap") is None
    # Exercise productive genitive, the competing verbal head and the disabled bucket.
    e.owner_kind = lambda _: "genitive"
    assert e.channel(("köyün", "yolu", "."), 1, "yol") == "genitive_at_end"
    assert e.channel(("köyün", "yolu", "açması"), 1, "yol") is None
    e.owner_kind = lambda _: "bare"
    assert e.channel(("ders", "planı"), 1, "plan") == "compound_roles_at_end"
    old = dict(accepted=False, reason="P180_BPE", risk_score=0.4, calibrated_probability=None)
    parent = SimpleNamespace(decide=lambda *args: old)
    enabled = ["P180_BPE/linked_pair"]
    gate = BoundGate(model.Gate(parent, enabled), scorer_id="a3", a1_contract_id="a1", model_id="pilot")
    assert gate.decide(words[1], new, True, True)["accepted"]
    assert not gate.decide(words[1], new, False, True)["accepted"]
    assert not gate.decide(words[1], new, True, False)["accepted"]
    assert not gate.decide(words[1], dict(new, known_name_ambiguity={"veto": True}), True, True)["accepted"]
    assert not model.admit(old, new, [])["accepted"]
    assert not model.admit(dict(old, reason="P181_PATH_VETO"), new, enabled)["accepted"]
    existing = dict(old, accepted=True, reason="P181_PAIRED_ACCEPT")
    assert model.admit(existing, new, enabled) is existing
    print(f"P184 hazırlık kontrolü geçti. {len(focus)} arşiv kaydı, P21 kilidi, fiziksel ek ID, tamlama ve veto kontrolleri.")
