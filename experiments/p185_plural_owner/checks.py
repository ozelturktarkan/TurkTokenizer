"""Small contract fixtures. No CALIB or DEV inference in the preparation check."""
from types import SimpleNamespace

from a23.runtime import BoundGate
from codec_p21 import Tokenizer
from typed_candidates_p21 import Analyzer
from experiments.p182_object_scope.model import Observations
from experiments.p185_plural_owner import model


def controls(provider, codec):
    obs = Observations(provider, codec)
    raw, root = "kitapları", "kitap"
    target = next(p for p in provider.candidates(raw)["paths"] if model.plural_alternative(p["key"])
                  and model.parse(p["key"])[0] == root)
    key = target["key"]
    singular, plural = obs.ids(raw, (key, model.plural_alternative(key)))
    d = {"path":target, "known_name_ambiguity":{"veto":False}, "context_evidence":{"present":True},
         model.p184.MARK:dict(channel="linked_pair", left="ders", root=root, key=key, suffix_id=singular)}
    # Isolate the nominal-owner precondition with a controlled P181D decision.
    def select_owner(words, j, paths, codec):
        return {"path":next(p for p in paths if model.parse(p["key"])[2] == (model.PL, model.GEN))}
    old = dict(accepted=True, reason=model.ADMISSION, risk_score=None, calibrated_probability=None)
    prior = SimpleNamespace(decide=lambda *args:old)
    evidence = model.Attachment(SimpleNamespace(obs=obs), SimpleNamespace(choose=select_owner), prior)
    examples = [
        ("Onların ders kitapları var .", True),
        ("ONLARIN elektronik ders kitapları var .", True),
        ("Onların ders kitapları", True),
        ("Öğrencilerin ders kitapları yok .", True),
        ("Onun ders kitapları var .", False),
        ("Onların temsilcisinin ders kitapları var .", False),
        ("Onların aldığı ders kitapları var .", False),
        ("Onların , ders kitapları var .", False),
        ("Onların dosyaları ve ders kitapları var .", False),
        ("Onların ders kitapları başvurusu var .", False),
        ("Onların ders kitapları getirmesi bekleniyor .", False),
        ("Onların ders kitapları yok edildi .", False),
    ]
    results = []
    for text, expected in examples:
        words = tuple(text.split())
        x = evidence.attach(words, words.index(raw), d)
        assert (model.MARK in x) == expected, text
        results.append(dict(text=text, expected=expected, observed=model.MARK in x))
        assert x["path"] is target and model.MARK not in d
        if expected:
            assert x[model.MARK]["plural_id"] == plural
    words = ("Onların", "ders", raw, "var")
    active = evidence.attach(words, 2, d)
    gate = BoundGate(model.Gate(prior), scorer_id="fixture", a1_contract_id="fixture", model_id="fixture")
    assert gate.decide(raw, active, True, True)["reason"] == model.VETO
    assert gate.decide(raw, d, True, True) == old
    assert gate.decide(raw, active, False, True)["reason"] == "INCOMPLETE_SEARCH"
    assert gate.decide(raw, active, True, False)["reason"] == "MORPH_VOCAB_MISS"
    for accepted, reason in ((True, "P181_PAIRED_ACCEPT"), (False, "P180_BPE")):
        decision = dict(old, accepted=accepted, reason=reason)
        assert model.Gate(SimpleNamespace(decide=lambda *a:decision)).decide(raw, active, True, True) == decision
    evidence.gate = SimpleNamespace(decide=lambda *a:{"accepted":False})
    assert model.MARK not in evidence.attach(("Öğrencilerin","ders",raw,"var"), 2, d)
    evidence.obs = SimpleNamespace(provider=provider, codec=codec, ids=lambda *a:None)
    assert evidence.attach(words, 2, d) is d
    return results


def check():
    from experiments.p185_plural_owner.pilot import archived
    controls(Analyzer(), Tokenizer())
    archived()
    print("P185 hazırlık kontrolü geçti. 12 bağlam, iki fiziksel ek yolu, kapı kapsamı ve P184 arşivi doğrulandı.")
