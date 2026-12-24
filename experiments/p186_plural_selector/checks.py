"""Synthetic contract checks only. The caller starts the actual corpus experiment."""
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from codec_p21 import Tokenizer
from typed_candidates_p21 import Analyzer
from experiments.p186_plural_selector import model
from experiments.p186_plural_selector.calibration import policy


def check():
    codec, analyzer = Tokenizer(), Analyzer()
    class BaseScorer:
        model_id = "fixture"
        def score(self, words, index, keys):
            values = tuple(2.0 if model.p185.plural_alternative(k) else 0.0 for k in keys)
            return Scores(values, values, (0.0,)*len(keys))
    base = BaseScorer()
    original = checked_ranker(base)
    allow = SimpleNamespace(decide=lambda *args:dict(accepted=True, reason="fixture", risk_score=None,
                                                     calibrated_probability=None), model_id="fixture")
    lex = model.p185.p184.Evidence(analyzer, codec, {"ders":{root:{"linked":1, "other":0} for root in ("kitap","defter")}})
    prior = model.p185.p184.Ranker(original, lex)
    prior = model.p185.p184.Ranker(prior, model.p185.Attachment(lex, original, allow))
    parent = SimpleNamespace(ranker=prior, scorer=base, gate=allow, a1_contract_id="fixture")
    scorer = model.Scorer(parent)
    ranker = model.Ranker(prior, scorer)
    def gate(groups):
        return BoundGate(model.Gate(allow, groups), scorer_id=scorer.model_id, a1_contract_id="fixture", model_id="test")
    ids = set()
    for raw in ("kitapları","defterleri"):
        words = ("Onların","ders",raw,"var",".")
        paths = analyzer.candidates(raw)["paths"]
        d = ranker.choose(words, 2, paths, codec)
        w = d[model.MARK]
        assert w["key"] != d["path"]["key"] == w["rival"]
        assert w["plural_id"] == model.target_id(d["path"],codec,raw)
        ids.add(w["plural_id"])
        assert gate(("pronoun",)).decide(raw,d,True,True)["accepted"]
        assert not gate(()).decide(raw,d,True,True)["accepted"]
        assert not gate(("pronoun",)).decide(raw,d,False,True)["accepted"]
        assert not gate(("pronoun",)).decide(raw,d,True,False)["accepted"]
        assert not gate(("pronoun",)).decide(raw,dict(d,known_name_ambiguity={"veto":True}),True,True)["accepted"]
        for words in (("Onun","ders",raw,"var"), ("Onların","aldığı","ders",raw,"var"),
                      ("Onların","ders",raw,"başvurusu","var"), ("Onların",",","ders",raw,"var")):
            i = words.index(raw)
            assert ranker.choose(words,i,paths,codec) == prior.choose(words,i,paths,codec)
    assert len(ids) == 2
    def row(role, outcome):
        return dict(role=role, group="pronoun", outcome=outcome)
    fit, good = row("train","correct"), row("threshold","correct")
    assert policy([fit,good])["enabled"] == ["pronoun"]
    for rows in ([], [good], [fit], [fit,good,row("threshold","wrong")], [fit,good,row("fit","unknown")]):
        assert not policy(rows)["enabled"]
    print("P186 hazırlık kontrolü geçti. İki fiziksel çoğul ID, A3 seçimi, A2 kabul/ret, karşı örnek ve kalibrasyon denetlendi.")
