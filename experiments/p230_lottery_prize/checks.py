"""Verify the package, rule boundaries and inherited decisions without running the pilot."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p229_draw_amount.checks import observed
from .model import BASE, MARK, NOUN, VERB, LotteryGate, LotteryScorer, witness
from .pilot import OUTPUTS, P229_RUN, PLAN, ROOT, digest, material, previous


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    verified(P229_RUN / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
    panel = material()
    plan = read(PLAN)
    fit, cut = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert fit and cut and fit.isdisjoint(cut)
    assert (fit | cut).isdisjoint({c["document"] for c in panel}) and not any(plan["overlap_signatures"].values())
    reserved = set(plan["context_by_id"].values())
    for case in panel:
        for text in (case["text"], case["following"]):
            assert not text or signature(prepare_text(text)) not in reserved
        assert witness(*observed(case["text"], case["raw"])) == (case["role"] == "target")

    positive = "Piyango çekilişinden ödül kazanıldığına dair bir haber geldi."
    assert witness(*observed(positive, "çekilişinden"))
    for text in (
        "Piyango çekilişinden ödül (para veya tatil) kazanılmadığına inanıyor.",
        "Piyango çekilişinden çıktı. Ödül kazanıldığına inanıyor.",
        "Piyango çekilişinden ödül (para başka yarışmada) kazanıldığına inanıyor.",
        "Piyango çekilişinden ödül (para, tatil kazanıldığına inanıyor.",
        "Piyango çekilişinden ödül söz edildi, başka yarışmada kazanıldığına inanıyor.",
        "Geri çekilişinden ödül kazanıldığına inanıyor.",
    ):
        assert not witness(*observed(text, "çekilişinden")), text

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            scores = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(scores, scores, (0.0,) * len(keys))

    parent = Fixed()
    scorer = LotteryScorer(parent)
    coords = observed(positive, "çekilişinden")
    after = scorer.score(*coords, (VERB, NOUN))
    assert after.total[1] > after.total[0] and after.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), ("other", VERB, NOUN)):
        assert scorer.score(*coords, keys) == parent.score(*coords, keys)

    class ExistingGate:
        def decide(self, raw, decision, done, can):
            return decision["existing"]

    from .pilot import CONTROL_ARMS
    gate = LotteryGate(ExistingGate(), {}, {})
    for row in read(P229_RUN / "decisions.json"):
        arm = CONTROL_ARMS[row["name"]]
        assert previous.same(row[arm], row["P229"])
        expected = row[arm]["admission"]
        assert gate.decide(row["raw"], {"existing": expected}, True, True) == expected
    assert MARK != "p229_amount_prize"
    print(f"P230 hazır. Bir hedef, dört kontrol. CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
