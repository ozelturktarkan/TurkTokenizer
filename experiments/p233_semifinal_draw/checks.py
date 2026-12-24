"""Fast preparation checks; the measured pilot is started by the user."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p229_draw_amount.checks import observed
from .model import BASE, MARK, NOUN, VERB, SemifinalDrawGate, SemifinalDrawScorer, preceding_sentence, witness
from .calibration import previous_text
from .pilot import ABLATIONS, OUTPUTS, P232_RUN, PLAN, ROOT, archived_reference, digest, material, previous, same


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    verified(P232_RUN / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
    panel = material()
    plan = read(PLAN)
    fit, cut = set(plan["fit_documents"]), set(plan["threshold_documents"])
    assert fit and cut and fit.isdisjoint(cut)
    assert (fit | cut).isdisjoint({c["document"] for c in panel}) and not any(plan["overlap_signatures"].values())
    reserved = set(plan["context_by_id"].values())
    target = panel[0]
    coords = observed(target["text"], target["raw"])
    prior = target["preceding"]
    assert not witness(*coords)
    for c in panel:
        for txt in (c["text"], c["following"], c.get("preceding", "")):
            assert not txt or signature(prepare_text(txt)) not in reserved
        with preceding_sentence(c.get("preceding", "")):
            assert witness(*observed(c["text"], c["raw"])) == (c["role"] == "target")
        with preceding_sentence(prior):
            assert witness(*observed(c["text"], c["raw"])) == (c["role"] == "target")
    for text in (*ABLATIONS.values(), prior.replace("bölünmüştür", "bölünmemiştir"),
                 prior + " Başka bir konuya geçildi."):
        with preceding_sentence(text):
            assert not witness(*coords)
    with preceding_sentence(prior):
        for text in (target["text"].replace("38", "39"), target["text"].replace("sonra", "önce"),
                     target["text"].replace("yarı-finallerde", "sınavlarda"),
                     target["text"].replace("yapacağı", "yapmayacağı")):
            assert not witness(*observed(text, target["raw"])), text
        with preceding_sentence(""):
            assert not witness(*coords)
        assert witness(*coords)
    assert not witness(*coords)
    texts = {("3.1", "3.1.1"): "ilk", ("3.1", "3.1.3"): "üçüncü", ("3.2", "3.2.2"): "başka belge"}
    assert previous_text("3.1", "3.1.2", texts) == "ilk"
    assert previous_text("3.1", "3.1.3", texts) == previous_text("3.2", "3.2.1", texts) == ""

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            values = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(values, values, (0.0,) * len(keys))

    parent = Fixed()
    scorer = SemifinalDrawScorer(parent)
    assert scorer.score(*coords, (VERB, NOUN)) == parent.score(*coords, (VERB, NOUN))
    with preceding_sentence(prior):
        promoted = scorer.score(*coords, (VERB, NOUN))
    assert promoted.total[1] > promoted.total[0] and promoted.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), ("other", VERB, NOUN)):
        with preceding_sentence(prior):
            assert scorer.score(*coords, keys) == parent.score(*coords, keys)
    negative = observed("Piyango çekilişinden ödül kazanıldığına inanıyor.", "çekilişinden")
    assert scorer.score(*negative, (VERB, NOUN)) == parent.score(*negative, (VERB, NOUN))

    class FrozenGate:
        def decide(self, raw, decision, done, can):
            return decision["existing"]

    gate = SemifinalDrawGate(FrozenGate(), {}, {})
    assert MARK != "p232_draw_groups_formed"
    for row in read(P232_RUN / "decisions.json"):
        reference = archived_reference(row)
        assert same(row["P232"], reference)
        old = reference["admission"]
        assert gate.decide(row["raw"], {"existing": old, "p232_draw_groups_formed": True}, True, True) == old
    print(f"P233 hazır. 1 hedef, 7 kontrol ve 3 önceki cümle karşılaştırması. CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
