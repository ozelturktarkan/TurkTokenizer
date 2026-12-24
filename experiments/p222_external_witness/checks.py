from collections import Counter
from math import isclose
from types import SimpleNamespace

from a23.runtime import BoundGate
from experiments.p180_bulk_admission.model import Gate as ParentGate
from experiments.p181_path_support.combined import CombinedGate, FIELD
from experiments.p181_path_support.functional import FunctionalGate
from experiments.p181_path_support.model import Gate as WitnessGate
from experiments.p184_compound_gate.model import Gate as CompoundGate
from experiments.p185_plural_owner.model import Gate as OwnerGate
from experiments.p198_input_lm.data import read
from experiments.p221_surname_reference.gate import person_context
from morphology_p21 import make_path
from .gate import add_frequency, keys, value, variant
from .sources import BASE, donors, panel


def check_pipeline():
    raw = "Örnekoğlu"
    path = make_path(raw, "PROPN", [], "PROPN")["key"]

    class Base:
        frequencies = {"words": {}, "paths": {}}

        def decide(self, raw, d, done, can):
            observed = self.frequencies["paths"].get(d["path"]["key"], 0)
            return {"accepted": False, "reason": "fixture", "risk_score": .8 if observed else .2}

    parent = ParentGate(Base(), {"threshold": .81, "weights": [1., 1., 0., 0.], "tables": [{}, {}, {}, {}]})
    combined = CombinedGate(parent, WitnessGate(parent, {}, {}), FunctionalGate(parent, SimpleNamespace(family=lambda k: None), {}))
    gate = BoundGate(OwnerGate(CompoundGate(combined, [])), scorer_id="s", a1_contract_id="a", model_id="frozen")
    core = dict(path={"key": path}, candidate_paths=1, known_name_ambiguity={"veto": False}, context_evidence={"a": 1})
    decision = dict(core, **{FIELD: (core, True, core, True)})
    votes = {k: {"A": [(False, "x")]} for k in keys(raw, path)}
    for extra in (False, True):
        fork, first, _ = variant(gate, dict(raw=raw, key=path), "A", {"x"}, votes, .9, extra, "check")
        assert first.decide(raw, core, True, True)["accepted"] == extra
        assert fork.decide(raw, decision, True, True)["accepted"] == extra
    assert not gate.decide(raw, decision, True, True)["accepted"]
    assert parent.model["tables"] == [{}, {}, {}, {}] and not parent.base.frequencies["paths"]


def check():
    check_pipeline()
    rows, targets = panel()
    pins = read(BASE / "preparation.json")["target_lines"]
    if sorted(targets) != pins:
        raise ValueError("Önceden sabitlenen 14 kaynak konumu farklı")
    witnesses = donors(rows)
    if len(witnesses) != 12 or len({w["document"] for w in witnesses}) != 12:
        raise ValueError("12 ayrı dış belge bekleniyordu")
    for w in witnesses:
        assert w["text"][w["start"]:w["end"]] == w["raw"] == w["lemma"]
    # A positive external vote adds one document; a repeated target sentence cannot vote.
    votes = {"own": [(False, "a")], "other": [(False, "a"), (True, "b")]}
    assert isclose(value(votes, .9, "own", {"a"}), value({}, .9, extra=True))
    assert value(votes, .9, "own", {"a"}, True) > value(votes, .9, "own", {"a"})
    freq = {"words": {"Örnekoğlu": {"eski": 2}}, "paths": {"eski": 2}}
    new = add_frequency(freq, "Örnekoğlu", "yalın")
    assert new["words"]["Örnekoğlu"] == {"eski": 2, "yalın": 1} and new["paths"]["yalın"] == 1
    assert freq == {"words": {"Örnekoğlu": {"eski": 2}}, "paths": {"eski": 2}}
    for text, ok in [("Oya Örnekoğlu geldi", True), ("Oya Örnekoğlu Caddesi", False),
                     ("Oya Örnekoğlu Vakfı", False)]:
        i = text.index("Örnekoğlu")
        assert person_context(text, i, i+len("Örnekoğlu"), {"oya"})[0] == ok
    counts = Counter(r["group"] for r in rows)
    assert counts["target"] == 76 and counts["place_org"] == 33
