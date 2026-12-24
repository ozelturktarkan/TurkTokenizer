from types import SimpleNamespace

from experiments.p198_input_lm.data import read
from experiments.p242_dative_aorist.model import DATIVES, FINITE, INCOME, MARK, VERB_IDS
from .material import P242, load_material, verify_inputs
from .pilot import WitnessGate


def preflight():
    verify_inputs()
    sources, panel = load_material()
    frozen = read(P242 / "gate.json")
    for r in panel:
        left = r["P242"]
        if r["group"] == "target":
            assert r["evidence"] and left["key"] == FINITE and left["ids"] == VERB_IDS and left["route"] == "BPE"
        elif r["group"] == "income":
            assert left["route"] == "MORPH" and left["key"] == INCOME and left["emitted"] == [216933]
        assert r["text"].startswith(r["surface"], r["start"])
    assert len(sources) == 3 and len(frozen["threshold_documents"]) == 17
    assert not frozen["support"]["threshold"].get("changed", 0)
    prior = dict(risk_score=0.5, threshold=0.8, accepted=False)
    stub = SimpleNamespace(a1_contract_id="a1", scorer_id="a3", model_id="parent",
                           decide=lambda *_: prior)
    gate = WitnessGate(stub, dict(a1="a1", a3="a3", parent_a2="parent", threshold=0.8, weight=2.))
    neg = '["gel","VERB",[["POLARITY_NEG","-"],["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"]'
    d = {"path": {"key": FINITE}, MARK: {"dative_key": sorted(DATIVES)[0], "right_key": neg}}
    assert gate.decide("gelir", d, True, True)["accepted"]
    assert gate.decide("gelir", {"path": d["path"]}, True, True) is prior
    assert gate.decide("gelir", dict(d, path={"key": INCOME}), True, True) is prior
    assert gate.decide("ister", d, True, True) is prior
    prior.update(risk_score=None)
    assert gate.decide("gelir", d, False, True) is prior
    print("P243 hazırlığı doğrulandı. Üç ayrı TRAIN belgesi, dört hedef, 6+6 ve iki ek kontrol.")
