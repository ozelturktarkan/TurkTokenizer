"""Quick structural checks for the launcher; the measured pilot runs separately."""
import json
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p228_draw_money import model as previous_model
from .model import BASE, MARK, NOUN, VERB, AmountGate, AmountScorer, witness
from .pilot import OUTPUTS, P228_RUN, PLAN, ROOT, digest, material


def observed(text, raw):
    ctx = prepare_text(text)
    u, = (u for u in ctx.units if text[u.start:u.end] == raw)
    return ctx.words(u), u.index


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    verified(P228_RUN / "receipt.json", digest(previous_model.BASE / "preparation.json"), OUTPUTS)
    panel = material()
    plan = read(PLAN)
    fit, threshold = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert fit and threshold and fit.isdisjoint(threshold)
    assert (fit | threshold).isdisjoint({r["document"] for r in panel})
    assert not any(plan["overlap_signatures"].values())
    reserved = set(plan["context_by_id"].values())
    for case in panel:
        for text in (case["text"], case["following"]):
            assert not text or signature(prepare_text(text)) not in reserved
        words, index = observed(case["text"], case["raw"])
        assert witness(words, index) == (case["role"] == "target"), case["name"]
        assert previous_model.witness(words, index) == (case["name"] == "Mimey")

    archived = {r["name"]: r for r in read(P228_RUN / "decisions.json")}
    mimey = archived["Mimey"]["P228"]
    assert mimey["key"] == NOUN and mimey["ids"] == [140315, 223524]
    assert mimey["route"] == "BPE" and mimey["emitted"] == [468, 934, 523]
    for name in ("Kabardiya", "Kütüphane"):
        assert archived[name]["preserved"] and archived[name]["P228"]["route"] == "MORPH"

    positive = "Konuk çekilişten kazandığı 5 lira ödülünü aldı."
    assert witness(*observed(positive, "çekilişten"))
    for text in (
        "Konuk çekilişten kazanmadığı 1 milyon dolar ödülünü sordu.",
        "Konuk çekilişten kazandığı 1 milyon dolar borcunu ödedi.",
        "Konuk çekilişten kazandığı 1 milyon oy ödülünü anlattı.",
        "Konuk çekilişten çıktı. Başka yerde kazandığı 1 milyon dolar ödülünü aldı.",
        "Konuk çekilişten kazandığı 1 milyon dolar ile festival ödülünü aldı.",
        "Ordunun geri çekilişten kazandığı 1 milyon dolar ödülünü yazdılar.",
        "Konuk çekilişten kazandığı 1 milyon dolar.",
        "Konuk çekilişten kazandığı milyon dolar ödülünü aldı.",
    ):
        assert not witness(*observed(text, "çekilişten")), text

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            values = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(values, values, (0.0,) * len(keys))

    parent = Fixed()
    scorer = AmountScorer(parent)
    coords = observed(positive, "çekilişten")
    changed = scorer.score(*coords, (VERB, NOUN))
    assert changed.total[1] > changed.total[0] and changed.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), ("other", VERB, NOUN)):
        assert scorer.score(*coords, keys) == parent.score(*coords, keys)
    mimey_case = next(r for r in panel if r["name"] == "Mimey")
    coords = observed(mimey_case["text"], mimey_case["raw"])
    assert scorer.score(*coords, (VERB, NOUN)) == parent.score(*coords, (VERB, NOUN))

    class ExistingGate:
        def decide(self, raw, decision, done, can):
            return decision["preserved_admission"]

    gate = AmountGate(ExistingGate(), {}, {})
    assert MARK != previous_model.MARK
    for name in archived:
        reference = archived[name]["P228"]["admission"]
        decision = {"preserved_admission": reference, previous_model.MARK: name == "Mimey"}
        assert gate.decide("", decision, True, True) == reference
    assert json.loads(NOUN)[2] == [["CASE_ABL", "-"]]
    print(f"P229 hazır. Bir hedef, üç kontrol. CALIB planında {len(fit)} uyum ve {len(threshold)} eşik belgesi.")
