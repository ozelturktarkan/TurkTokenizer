"""Fast preparation checks; the measured pilot is started by the user."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p229_draw_amount.checks import observed
from .model import BASE, MARK, NOUN, VERB, GroupDrawGate, GroupDrawScorer, witness
from .pilot import OUTPUTS, P230_RUN, PLAN, ROOT, archived_reference, digest, material, previous, same


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    verified(P230_RUN / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
    panel = material()
    plan = read(PLAN)
    fit, cut = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert fit and cut and fit.isdisjoint(cut)
    assert (fit | cut).isdisjoint({c["document"] for c in panel}) and not any(plan["overlap_signatures"].values())
    reserved = set(plan["context_by_id"].values())
    for c in panel:
        for text in (c["text"], c["following"]):
            assert not text or signature(prepare_text(text)) not in reserved
        assert witness(*observed(c["text"], c["raw"])) == (c["role"] == "target")
    positive = "Grup kuraları çekilişinden sonra eşleşmeler duyuruldu."
    coords = observed(positive, "çekilişinden")
    assert witness(*coords)
    for text in ("Kupa çekilişinden sonra başladılar.", "Grup kuraları çekilişinden önce başladılar.",
                 "Grup kuraları, çekilişinden sonra duyuruldu.", "Grup kuraları çekilişinden çok sonra geldiler.",
                 "Grup kuraları değişti. Ordunun geri çekilişinden sonra geldiler.",
                 "O pimin çekilişinden sonra olaylar gelişti."):
        assert not witness(*observed(text, "çekilişinden")), text

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            values = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(values, values, (0.0,) * len(keys))

    parent = Fixed()
    scorer = GroupDrawScorer(parent)
    promoted = scorer.score(*coords, (VERB, NOUN))
    assert promoted.total[1] > promoted.total[0] and promoted.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), ("other", VERB, NOUN)):
        assert scorer.score(*coords, keys) == parent.score(*coords, keys)
    negative = observed("Piyango çekilişinden ödül kazanıldığına inanıyor.", "çekilişinden")
    assert scorer.score(*negative, (VERB, NOUN)) == parent.score(*negative, (VERB, NOUN))

    class FrozenGate:
        def decide(self, raw, decision, done, can):
            return decision["existing"]

    gate = GroupDrawGate(FrozenGate(), {}, {})
    assert MARK != "p230_reported_prize"
    for row in read(P230_RUN / "decisions.json"):
        reference = archived_reference(row)
        assert same(row["P230"], reference)
        old = reference["admission"]
        assert gate.decide(row["raw"], {"existing": old, "p230_reported_prize": True}, True, True) == old
    print(f"P231 hazır. 1 hedef, 5 kontrol. CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
