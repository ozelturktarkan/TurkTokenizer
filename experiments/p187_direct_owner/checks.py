"""Preparation checks on fixtures and on the archived target identities."""
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from codec_p21 import Tokenizer
from typed_candidates_p21 import Analyzer
from experiments.p187_direct_owner import model
from experiments.p187_direct_owner.calibration import policy
from experiments.p187_direct_owner.pilot import targets


def check():
    targets()
    codec, analyzer = Tokenizer(), Analyzer()

    class Base:
        model_id = "fixture"

        def score(self, words, index, keys):
            values = tuple(2.0 if model.p185.plural_alternative(k) or
                           model.p185.parse(k)[2] == (model.p185.PL, model.p185.GEN) else 0.0 for k in keys)
            return Scores(values, values, (0.0,)*len(keys))

    base = Base()
    original = checked_ranker(base)
    allow = SimpleNamespace(decide=lambda *args: dict(accepted=True, reason="fixture", risk_score=None,
                                                       calibrated_probability=None), model_id="fixture")
    lex = model.p185.p184.Evidence(analyzer, codec, {})
    inner = model.p185.p184.Ranker(original, lex)
    parent = model.p185.p184.Ranker(inner, model.p185.Attachment(lex, original, allow))
    scorer = model.Scorer(SimpleNamespace(ranker=parent, scorer=base, gate=allow, a1_contract_id="fixture"))
    ranker = model.Ranker(parent, scorer)

    def gate(enabled):
        return BoundGate(model.Gate(allow, enabled), scorer_id=scorer.model_id, a1_contract_id="fixture", model_id="test")

    ids = set()
    for raw in ("kitapları", "defterleri"):
        paths = analyzer.candidates(raw)["paths"]
        for words, group in [(("Onların", raw, "var", "."), "pronoun/adjacent"),
                             (("Onların", "da", raw, "var", "."), "pronoun/clitic"),
                             (("Öğrencilerin", raw, "var", "."), "nominal/adjacent"),
                             (("Öğrencilerin", "de", raw, "var", "."), "nominal/clitic")]:
            i = words.index(raw)
            new = ranker.choose(words, i, paths, codec)
            w = new[model.MARK]
            assert w["group"] == group and w["owner_index"] == 0
            assert w["rival"] == new["path"]["key"] and w["singular_id"] != w["plural_id"]
            assert model.p185.target_id(new["path"], codec, raw) == w["plural_id"]
            ids.add(w["plural_id"])
            assert gate([group]).decide(raw, new, True, True)["accepted"]
            assert not gate([]).decide(raw, new, True, True)["accepted"]
            assert not gate([group]).decide(raw, new, False, True)["accepted"]
            assert not gate([group]).decide(raw, new, True, False)["accepted"]
            assert not gate([group]).decide(raw, dict(new, known_name_ambiguity={"veto":True}), True, True)["accepted"]
        for words in (("Onun",raw), ("Onların",",",raw), ("Onların","ders",raw), ("Onların",raw,"okuması"),
                      ("Onların",raw,"çok","okuması")):
            i = words.index(raw)
            assert ranker.choose(words,i,paths,codec) == parent.choose(words,i,paths,codec)
    assert len(ids) == 2
    group = "nominal/adjacent"
    def row(role, outcome):
        return dict(role=role, group=group, outcome=outcome)
    train, threshold = row("train","correct"), row("threshold","correct")
    assert policy([train,threshold])["enabled"] == [group]
    assert policy([row("fit","correct"),threshold])["enabled"] == [group]
    for rows in ([], [train], [threshold], [train,threshold,row("fit","unknown")], [train,threshold,row("threshold","wrong")]):
        assert not policy(rows)["enabled"]
    print("18 kaynak hedefi, 13/5 başlangıç paydası, iki fiziksel çoğul ID, A2 güven koşulları ve karşı örnekler doğrulandı.")
