"""Fast fixture checks only; no corpus scoring or calibration."""
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from experiments.p191_person_pair import calibration, model, pilot


def check():
    rows = pilot.targets()
    assert len(rows) == 19
    assert "İlham" in model.entries(model.GIVEN) and "Gencer" in model.entries(model.LEXICON)
    given, last = "Örnekad", "Örneksoy"
    paths, lookup, spellings = {}, {}, {}
    for raw in (given, last):
        options = []
        for pos in ("NOUN", "PROPN"):
            key = model.bare(raw,pos)
            lookup["ROOT",key] = len(lookup)+1
            spellings[lookup["ROOT",key]] = raw
            options.append(dict(key=key, root=model.lower(raw), root_pos=pos, final_pos=pos, events=[],
                                parts=[dict(kind="ROOT",key=key,surface=raw)]))
        paths[raw] = options
    provider = SimpleNamespace(candidates=lambda s:dict(paths=paths.get(s,[]),search_complete=True))
    codec = SimpleNamespace(lookup=lookup,decode=lambda ids:"".join(spellings[j] for j in ids))

    class Initial:
        def score(self, words, index, keys):
            v = tuple(4.0 if model.parse(k)[1]=="NOUN" else 0.0 for k in keys)
            return Scores(v,v,(0.0,)*len(keys))

    base = Initial()
    accept = dict(accepted=True,reason="fixture",risk_score=None,calibrated_probability=None)
    parent = SimpleNamespace(scorer=base, analyzer=provider, codec=codec, ranker=checked_ranker(base),
                             gate=SimpleNamespace(decide=lambda *args:dict(accept)))
    scorer = object.__new__(model.Scorer)
    scorer.parent, scorer.provider, scorer.codec = base, provider, codec
    scorer.given, scorer.registered = {given}, {last}
    ranker = model.Ranker(parent,scorer)
    for i, group in enumerate(model.GROUPS):
        words = (given,last,"geldi")
        raw = words[i]
        decision = ranker.choose(words,i,paths[raw],codec)
        w = decision[model.MARK]
        assert decision["path"]["key"] == model.bare(raw,"PROPN") and w["group"] == group
        assert w["common_id"] != w["proper_id"] and decision["margin"] < 1e-10
        for enabled in ((group,), ()):
            gate = BoundGate(model.Gate(parent.gate,enabled),scorer_id="fixture",a1_contract_id="A1",model_id="A2")
            assert gate.decide(raw,decision,True,True)["accepted"] == bool(enabled)
            assert not gate.decide(raw,decision,False,True)["accepted"]
            assert not gate.decide(raw,decision,True,False)["accepted"]
        assert model.MARK not in ranker.choose(words,i,paths[raw][:1],codec)
    for words in ((given,",",last), (given,"eksikliği"), ("az","miktarda",last), (given.upper(),last)):
        assert not any(scorer.witness(words,i) for i in range(len(words)))
    accept["accepted"] = False
    assert model.MARK not in ranker.choose((given,last),0,paths[given],codec)
    good = [dict(group="given",role=role,outcome="correct") for role in ("fit","threshold")]
    assert calibration.policy(good)["enabled"] == ["given"]
    for bad in ("wrong","unknown","unaligned"):
        assert not calibration.policy(good+[dict(good[1],outcome=bad)])["enabled"]
    assert not calibration.policy(good[:1])["enabled"]
    print("P191 hazırlığı doğrulandı. 19 kaynak konumu, fiziksel yollar, A2 ve kapsam kontrolleri geçti.")
