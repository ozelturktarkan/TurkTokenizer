"""Fast input and rule checks without loading trained weights or fitting A2."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from .model import BASE, NOUN, VERB, PrizeScorer, witness
from .pilot import PLAN, ROOT, digest, material


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    panel = material()
    plan = read(PLAN)
    fit = set(plan["fit_documents"])
    cut = set(plan["threshold_documents"])
    reserved = {r["document"] for r in panel}
    assert fit and cut and fit.isdisjoint(cut) and reserved.isdisjoint(fit | cut)
    assert not any(plan["overlap_signatures"].values())
    calib_signatures = set(plan["context_by_id"].values())

    def observed(text, raw):
        ctx = prepare_text(text)
        u, = (u for u in ctx.units if text[u.start:u.end] == raw)
        return ctx.words(u), u.index

    for case in panel:
        assert signature(prepare_text(case["text"])) not in calib_signatures
        assert witness(*observed(case["text"], case["raw"])) == (case["role"] == "target")
    positives = ["Konuk çekilişten para kazandı.", "Çekilişten para kazanmışlar!"]
    negatives = ["Ordunun geri çekilişten para kazandığı söylendi.", "Geri çekilişten para kazanmıştır.",
                 "Çekilişten para kazanmadı.", "Çekilişten para kazandı mı?", "Çekilişten çıktı. Para kazandı.",
                 "Çekilişten para kazanmak isteyenler bekliyor.", "Çekilişten para, sonra da bir bilet kazandı."]
    for phrases, expected in ((positives, True), (negatives, False)):
        for phrase in phrases:
            raw = "Çekilişten" if "Çekilişten" in phrase else "çekilişten"
            assert witness(*observed(phrase, raw)) == expected, phrase

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            totals = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(totals, totals, (0.0,) * len(keys))

    parent = Fixed()
    child = PrizeScorer(parent)
    words, index = observed(positives[0], "çekilişten")
    promoted = child.score(words, index, (VERB, NOUN))
    assert promoted.total[1] > promoted.total[0] and promoted.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), ("another", VERB, NOUN)):
        assert child.score(words, index, keys) == parent.score(words, index, keys)
    words, index = observed(negatives[1], "çekilişten")
    assert child.score(words, index, (VERB, NOUN)) == parent.score(words, index, (VERB, NOUN))
    print(f"P228 hazır. 1 hedef, 2 kontrol. CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
