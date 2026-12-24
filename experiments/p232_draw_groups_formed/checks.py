"""Fast preparation checks; the measured pilot is started by the user."""
from a23.runtime import Scores
from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p229_draw_amount.checks import observed
from .model import BASE, MARK, NOUN, VERB, GroupsFormedGate, GroupsFormedScorer, witness
from .pilot import OUTPUTS, P231_RUN, PLAN, ROOT, archived_reference, digest, material, previous, same


def check():
    for name, expected in read(BASE / "preparation.json")["inputs"].items():
        assert digest(ROOT / name) == expected, name
    verified(P231_RUN / "receipt.json", digest(previous.BASE / "preparation.json"), OUTPUTS)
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
    coords = observed("Çekilişten sonra gruplar oluştu.", "Çekilişten")
    assert witness(*coords)
    for other in (
        "Çekilişten önce gruplar oluştu.",
        "Çekilişten sonra gruplar oluşmadı.",
        "Çekilişten sonra gruplar oluştu mu?",
        "Çekilişten sonra gruplar belli oldu.",
        "Çekilişten sonra gruplar. Oluştu.",
        "Çekilişten sonra gruplar şu şekilde oluşacak.",
        "Ordunun geri çekilişten sonra gruplar oluşturduğu yazıldı.",
        "Geri çekilişten sonra gruplar oluştu.",
    ):
        words, index = observed(other, "Çekilişten" if other.startswith("Ç") else "çekilişten")
        assert not witness(words, index), other
    for record in read(ROOT / "research/p231-iyeliksiz-kura-p185.json")["rows"]:
        raw, = (w for w in record["sentence"].split() if w in ("çekilişten", "Çekilişten"))
        assert witness(*observed(record["sentence"], raw)) == (record["sentence"] == panel[0]["text"])

    class Fixed:
        model_id = a1_contract_id = "check"

        def score(self, words, index, keys):
            values = tuple(float(len(keys) - i) for i in range(len(keys)))
            return Scores(values, values, (0.0,) * len(keys))

    parent = Fixed()
    scorer = GroupsFormedScorer(parent)
    promoted = scorer.score(*coords, (VERB, NOUN))
    assert promoted.total[1] > promoted.total[0] and promoted.local == (2.0, 1.0)
    for keys in ((NOUN, VERB), (VERB,), ("other", VERB, NOUN)):
        assert scorer.score(*coords, keys) == parent.score(*coords, keys)
    negative = observed("Piyango çekilişinden ödül kazanıldığına inanıyor.", "çekilişinden")
    assert scorer.score(*negative, (VERB, NOUN)) == parent.score(*negative, (VERB, NOUN))

    class FrozenGate:
        def decide(self, raw, decision, done, can):
            return decision["existing"]

    gate = GroupsFormedGate(FrozenGate(), {}, {})
    assert MARK != "p231_group_draw"
    for row in read(P231_RUN / "decisions.json"):
        reference = archived_reference(row)
        assert same(row["P231"], reference)
        old = reference["admission"]
        assert gate.decide(row["raw"], {"existing": old, "p231_group_draw": True}, True, True) == old
    print(f"P232 hazır. 1 hedef, 6 kontrol. CALIB planında {len(fit)} uyum ve {len(cut)} eşik belgesi.")
