from types import SimpleNamespace

from a23.runtime import BoundGate
from experiments.p180_bulk_admission.model import Gate as ParentGate
from experiments.p181_path_support.combined import CombinedGate, FIELD
from experiments.p181_path_support.functional import FunctionalGate
from experiments.p181_path_support.model import Gate as WitnessGate
from experiments.p184_compound_gate.model import Gate as CompoundGate
from experiments.p185_plural_owner.model import Gate as OwnerGate
from .gate import corrected_gate, counts_for, evaluate_arm, person_context
from .source import BASE, correction, load_panel, read


def check():
    panel = load_panel()
    ids = read(BASE / "expected_ids.json")
    assert len(panel) == 160 and set(ids) == {r["raw"] for r in panel if r["group"] == "target"}
    assert len(ids) == 43 and len(set(ids.values())) == 43 and ids["Zeytinoğlu"] == 193521
    raw = "Örnekoğlu"
    old, new = correction(raw, raw + "+Noun+Prop+Noun+A3sg+Pnon+Nom")
    assert correction(raw + "'na", raw + "+Noun+Prop+Noun+A3sg+P3sg+Dat") is None
    for text, expected in (("Müdür Yardımcısı Oya Örnekoğlu geldi", True), ("Örnekoğlu Caddesi", False),
                           ("Oya Örnekoğlu Vakfı", False), ("Oya Örnekoğlu nun evi", False)):
        start = text.index(raw)
        assert person_context(text, start, start+len(raw), {"oya"})[0] == expected
    row = dict(raw=raw, original_key=old, corrected_key=new, document="A", mark="ilk")
    donors = [row, dict(row, document="B", mark="ikinci"), dict(row, document="C")]
    counts = counts_for(donors, "A", {"ilk"})
    assert counts == {(raw, old, new): 1}

    class Base:
        frequencies = {"words": {raw: {old: 3}}, "paths": {old: 3}}
        def decide(self, raw, decision, done, can):
            p = 0.95 if self.frequencies["words"][raw].get(new) else 0.2
            assert self.frequencies["paths"].get(new, 0) == self.frequencies["words"][raw].get(new, 0)
            return dict(accepted=p >= .8, risk_score=p, reason="base", threshold=.8)

    parent = ParentGate(Base(), dict(threshold=.8, tables=[{}]*4, weights=[0]*4))
    combined = CombinedGate(parent, WitnessGate(parent, {}, {}), FunctionalGate(parent, SimpleNamespace(family=lambda k: None), {}))
    frozen = BoundGate(OwnerGate(CompoundGate(combined, [])), scorer_id="s", a1_contract_id="a", model_id="g")
    core = dict(path={"key":new}, candidate_paths=1, known_name_ambiguity={"veto":False}, context_evidence={"test":True})
    d = dict(core, **{FIELD:(core, True, core, True)})
    original = frozen.decide(raw, d, True, True)
    pilot = corrected_gate(frozen, counts, "pilot")
    assert not original["accepted"] and original["reason"] == "P180_BPE"
    assert evaluate_arm(pilot, raw, d, original, [17], True, True, True)["reason"] == "P181_PAIRED_ACCEPT"
    assert evaluate_arm(pilot, raw, d, original, [17], True, True, False) == original
    assert evaluate_arm(pilot, raw, d, original, [17], False, True, True) == original
    assert corrected_gate(frozen, {}, "empty").decide(raw, d, True, True) == original
    assert frozen.decide(raw, d, True, True) == original
    assert parent.base.frequencies == {"words": {raw: {old: 3}}, "paths": {old: 3}}
