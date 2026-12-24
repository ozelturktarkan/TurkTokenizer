"""Read-only preparation checks for the CPU launcher."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p227_draw_witness.pilot import PLAN
from experiments.p229_draw_amount.checks import observed as coordinates
from experiments.p229_draw_amount.pilot import same
from experiments.p233_semifinal_draw import model as p233
from stable_p21 import ROOT, digest
from .model import BASE, NOUN, VERB, TicketDrawGate, TicketDrawScorer, preceding_sentence, purchase_count, witness
from .pilot import OUTPUTS, P233_RUN, material, observed, previous, ticket_variants


def check():
    for name, sha in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == sha, name
    verified(P233_RUN / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
    panel = material()
    target, retreat, *historical = panel
    assert target["ids"] == [140315, 223524] and target["source_annotation"]["features"] == "Case=Abl|Number=Sing"
    assert retreat["ids"] == [141065, 222991, 223157, 223524] and retreat["stored_p185"]["route"] == "MORPH"
    plan = read(PLAN)
    fit, cut = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert fit and cut and fit.isdisjoint(cut) and not any(plan["overlap_signatures"].values())
    assert (fit | cut).isdisjoint(c["document"] for c in panel)
    reserved = set(plan["context_by_id"].values())
    for c in panel:
        for txt in (c["text"], c["following"], c.get("preceding", "")):
            assert not txt or signature(prepare_text(txt)) not in reserved
        with preceding_sentence(c.get("preceding", "")):
            assert observed(c) == (c is target)
        with preceding_sentence(target["preceding"]):
            assert observed(c) == (c is target)
    prior = target["preceding"]
    assert purchase_count(prior) == "5 bin" and not observed(target)
    for label, case in ticket_variants(target):
        assert (case["preceding"], case["text"]) != (prior, target["text"]), label
        with preceding_sentence(case["preceding"]):
            assert not observed(case), label
    # A different quantity and a shorter, explicit reference to those tickets.
    short = dict(target, text="Çekilişten sonra bu 20 bilet tarandı, ikramiye çıkan bilet vardı.", raw="Çekilişten")
    with preceding_sentence("20 Millî Piyango bileti aldı."):
        assert observed(short) and not observed(target)
        with preceding_sentence("20 otobüs bileti aldı."):
            assert not observed(short)
        assert observed(short)
    assert not observed(short)

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            local = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(local, local, (0.0,) * len(keys))

    coords = coordinates(target["text"], target["raw"])
    parent = Fixed()
    scorer = TicketDrawScorer(parent)
    assert scorer.score(*coords, (VERB, NOUN)) == parent.score(*coords, (VERB, NOUN))
    with preceding_sentence(prior):
        promoted = scorer.score(*coords, (VERB, NOUN))
        assert promoted.total[1] > promoted.total[0] and promoted.local == (2.0, 1.0)
        for keys in ((NOUN, VERB), (VERB,), ("other", VERB, NOUN)):
            assert scorer.score(*coords, keys) == parent.score(*coords, keys)
    archive = {r["name"]: r for r in read(P233_RUN / "decisions.json")}
    assert set(archive) == {r["name"] for r in historical}

    class FrozenGate:
        def decide(self, raw, decision, done, can):
            return decision["existing"]

    gate = TicketDrawGate(FrozenGate(), {}, {})
    for c in historical:
        row = archive[c["name"]]
        if row["role"] == "control":
            assert same(row["reference"], row["P233"])
        prior_gate = row["P233"]["admission"]
        assert gate.decide(c["raw"], {"existing": prior_gate, p233.MARK: True}, True, True) == prior_gate
    semifinal = next(c for c in historical if archive[c["name"]]["role"] == "target")
    coords = coordinates(semifinal["text"], semifinal["raw"])
    with preceding_sentence(semifinal["preceding"]):
        assert p233.witness(*coords) and not witness(*coords)
    masks = read(P233_RUN / "result.json")["ablations"]
    assert len(masks) == 3
    for mask in masks:
        with preceding_sentence(mask["preceding"]):
            assert not p233.witness(*coords) and not witness(*coords)
    print(f"P234 hazır. 1 hedef, 9 kontrol, 4 bilet bağı kontrolü ve 3 P233 maskesi. "
          f"CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
