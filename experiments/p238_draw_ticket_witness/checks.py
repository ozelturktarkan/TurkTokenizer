"""Preparation checks; do not run either measured fold."""
from types import SimpleNamespace
from unittest.mock import Mock

from a23.runtime import BoundGate
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from stable_p21 import ROOT, digest
from .model import IDS, MARK, NOUN, RAW, TicketGate, compound
from .pilot import (ARCHIVE, BASE, CONCERT, OUTPUTS, PLURAL, SINGULAR, donor_record,
                    independent, local_link, material, previous, shared_config)


def check():
    for filename, sha in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / filename) == sha, filename
    verified(ARCHIVE / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
    config = shared_config()
    panel, old, masks = material()
    for name, other in ((SINGULAR, PLURAL), (PLURAL, SINGULAR)):
        c = panel[name]
        assert local_link(c) and old[name]["key"] == NOUN and old[name]["ids"] == IDS
        assert old[name]["route"] == "BPE" and old[name]["admission"]["threshold"] == config["threshold"]
        donor = donor_record(c, old[name], config)
        assert independent(donor, panel[other]) and not independent(donor, c)
        assert not independent(donor, dict(c, document=panel[other]["document"]))
    concert, archive = masks[CONCERT]
    assert concert["document"] == panel[SINGULAR]["document"] and not local_link(concert)
    assert not compound(("çekiliş", "ve", "konser", "biletini"), 0)
    assert compound(("çekiliş", "biletleri", "dağıttılar"), 0)
    assert set(masks) and len(masks) == 16 and len(panel) == 13

    # The same external observation can fall on either side of the unchanged cutoff.
    donor = dict(document="other", source="fixture", raw=RAW, key=NOUN, ids=IDS)
    frequencies = {"words": {RAW: {NOUN: 1}}, "paths": {NOUN: 3}}
    decision = {MARK: True, "path": {"key": NOUN}, "known_name_ambiguity": {"veto": False},
                "context_evidence": {"fixture": True}}
    for score, accepted in ((0.5, False), (0.9, True)):
        baseline = dict(accepted=False, reason="P236_BPE", risk_score=.2,
                        threshold=.8, calibrated_probability=None)
        parent = SimpleNamespace(decide=lambda *args: baseline)
        delegate = TicketGate(parent, {"threshold": .8, "mode": "evidence"}, frequencies, donor)
        assert delegate.frequencies["words"][RAW][NOUN] == 2 and delegate.frequencies["paths"][NOUN] == 4
        assert frequencies == {"words": {RAW: {NOUN: 1}}, "paths": {NOUN: 3}}
        delegate.score = Mock(return_value=score)
        gate = BoundGate(delegate, scorer_id="fixture", a1_contract_id="fixture", model_id="fixture")
        result = gate.decide(RAW, decision, True, True)
        assert result["accepted"] is accepted and result["donor_document"] == "other"
        assert result["threshold"] == baseline["threshold"] and result["risk_score"] == score
        assert gate.decide(RAW, dict(decision, **{MARK: False}), True, True) == baseline
        assert not gate.decide(RAW, decision, False, True)["accepted"]
        assert TicketGate(parent, {}, frequencies, None).decide(RAW, decision, True, True) == baseline
    print("P238 hazır. İki ayrı TRAIN belgesi, iki yön, yön başına bir tanık. "
          "11 özgün ve konser bileti dahil 16 bağlam kontrolü.")
