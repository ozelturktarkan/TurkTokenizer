"""Verify the launcher inputs and scoring contract without starting calibration."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p227_draw_witness.pilot import PLAN
from experiments.p229_draw_amount.checks import observed as coordinates
from experiments.p229_draw_amount.pilot import same
from experiments.p236_draw_ticket.model import MARK as P236_MARK
from stable_p21 import ROOT, digest
from .model import BASE, NOUN, VERB, TicketSaleGate, TicketSaleScorer, witness
from .pilot import OUTPUTS, P236_RUN, archived_masks, material, observed, previous, variants


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    verified(P236_RUN / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
    target, *controls = material()
    assert len(controls) == 12 and len({c["document"] for c in [target, *controls]}) == 12
    archive = {r["name"]: r for r in read(P236_RUN / "decisions.json")}
    assert set(archive) == {c["name"] for c in controls}
    assert sum(r["role"] == "target" for r in archive.values()) == 1
    plan = read(PLAN)
    fit, cut = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert fit and cut and fit.isdisjoint(cut) and not any(plan["overlap_signatures"].values())
    assert (fit | cut).isdisjoint(c["document"] for c in [target, *controls])
    reserved = set(plan["context_by_id"].values())
    for c in [target, *controls]:
        for text in (c["text"], c.get("preceding"), c.get("following")):
            assert not text or signature(prepare_text(text)) not in reserved
        assert observed(c) == (c is target)
    masks = list(variants(target))
    assert len({c["text"] for _, c in masks}) == 3
    for label, case in masks:
        assert not observed(case), label
    archived = list(archived_masks(controls))
    assert len({label for label, _, _ in archived}) == 13
    for label, case, ref in archived:
        assert not observed(case) and ref["emitted"], label
    coords = coordinates(target["text"], target["raw"])
    assert witness(*coordinates("Dün çekiliş biletleri de sattılar.", "çekiliş"))
    assert target["text"].count("sattılar") == 2
    assert "sattılar" in masks[-1][1]["text"]
    for sentence in ("Dün çekiliş biletini sattılar.", "Dün çekiliş, biletleri de sattılar.",
                     "Dün çekiliş biletleri de.", "Dün çekiliş için konser biletleri de sattılar."):
        assert not witness(*coordinates(sentence, "çekiliş"))

    class Fixed:
        a1_contract_id = model_id = "check"

        def score(self, words, index, keys):
            local = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(local, local, (0.0,) * len(keys))

    parent = Fixed()
    scorer = TicketSaleScorer(parent)
    promoted = scorer.score(*coords, (VERB, NOUN))
    assert promoted.total[1] > promoted.total[0] and promoted.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), (NOUN,), ("other", VERB, NOUN)):
        assert scorer.score(*coords, keys) == parent.score(*coords, keys)
    for _, case in masks:
        masked = coordinates(case["text"], case["raw"])
        assert scorer.score(*masked, (VERB, NOUN)) == parent.score(*masked, (VERB, NOUN))

    class FrozenGate:
        def decide(self, raw, decision, done, can):
            return decision["existing"]

    gate = TicketSaleGate(FrozenGate(), {}, {})
    for c in controls:
        row = archive[c["name"]]
        if row["role"] == "control":
            assert same(row["P236"], row["P235"])
        old = row["P236"]["admission"]
        assert gate.decide(c["raw"], {P236_MARK: True, "existing": old}, True, True) == old
    print(f"P237 hazır. 1 özgün hedef, 12 özgün kontrol, 3 yeni ve 13 arşiv bağlam kontrolü. "
          f"CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
