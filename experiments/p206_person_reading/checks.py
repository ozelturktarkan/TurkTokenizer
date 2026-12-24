from types import SimpleNamespace

from a23.runtime import BoundGate, Scores
from . import calibration, model


def check():
    words = ("Odamda", "Meral", "Aydın", ",", "“", "Geldik", "”", "dedi", ".")
    assert model.person_cue(words, 1, lambda _: True)[0] == "speech"
    assert model.person_cue(words, 1, lambda _: False) is None
    assert model.person_cue(words[:-2], 1, lambda _: True) is None
    assert model.person_cue(("Vergi", "Mahkemesi"), 0, lambda _: True) is None
    assert model.person_cue(("yazar", "Meral", "Aydın"), 1, lambda _: False)[0] == "title"
    group = "title/given"
    def row(role, outcome):
        return dict(group=group, role=role, document=role, outcome=outcome)
    rows = [row("fit", "correct"), row("threshold", "correct")]
    assert calibration.policy(rows)[0] == [group]
    assert not calibration.policy(rows[:1])[0]
    for label in ("unknown", "wrong", "veto"):
        assert not calibration.policy(rows+[row("fit", label)])[0]
    before = Scores((1., 0.), (1., 0.), (0., 0.))
    parent_score = SimpleNamespace(model_id="fixture", score=lambda *_: before)
    parent = SimpleNamespace(scorer=parent_score, gate=SimpleNamespace(model_id="fixture"), analyzer=None,
                             codec=None, a1_contract_id="fixture")
    keys = [model.pair.bare("Meral", pos) for pos in ("NOUN", "PROPN")]
    for enabled, changes in (([], False), ([group], True), (["title/surname"], False)):
        scorer = model.Scorer(parent, enabled)
        scorer.proper_neighbor = lambda _: True
        after = scorer.score(("yazar", "Meral", "Aydın"), 1, keys)
        assert (after.total[1] > after.total[0]) == changes
        if not changes:
            assert after is before
    delegate = SimpleNamespace(decide=lambda *_: dict(accepted=True, reason="parent"))
    gate = BoundGate(model.Gate(delegate, [group]), scorer_id="scorer",
                     a1_contract_id="a1", model_id="gate")
    parent_path = dict(path=dict(key=keys[0]), known_name_ambiguity={"veto": False}, context_evidence={"ok": True})
    witness = dict(group=group, proper=keys[1], proper_id=2, common_id=1)
    candidate = dict(parent_path, path=dict(key=keys[1]), **{model.MARK:witness})
    assert gate.decide("Meral", parent_path, True, True)["reason"] == "parent"
    assert gate.decide("Meral", candidate, True, True)["reason"] == "P206_PERSON_ACCEPT"
    assert not gate.decide("Meral", dict(candidate, path=dict(key=keys[0])), True, True)["accepted"]
    assert not gate.decide("Meral", candidate, False, True)["accepted"]
    assert not gate.decide("Meral", dict(candidate, known_name_ambiguity={"veto": True}), True, True)["accepted"]
    from .pilot import archive_controls
    assert len(archive_controls()) == 2
