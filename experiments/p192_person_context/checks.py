"""Synthetic ranking and gate contracts plus read-only source position checks."""
from types import SimpleNamespace

from a23.runtime import BoundGate, Scores, checked_ranker
from context_p21 import prepare_text
from experiments.p192_person_context import calibration, model, pilot
from experiments.p192_person_context.syntax import attachment


def check():
    for r in pilot.review_cases():
        ctx = prepare_text(r["text"])
        u, = [u for u in ctx.units if (u.start,u.end)==(r["start"],r["end"])]
        if r["kind"] == "confirmed":
            assert attachment(ctx.words(u),u.index), r["id"]
        if r["kind"] == "abstain" and u.index is not None:
            assert not any(attachment(ctx.words(u),j) for j in (u.index-1,u.index)), r["id"]
    assert len(pilot.targets()) == 19
    yes = [
        ("Üsteğmen Alper Yılmaz konuştu",1,"title"),
        ("görevlisi olan Alper Yılmaz'ın kardeşi",2,"title"),
        ("Alper Yılmaz'ın yönettiği tören",0,"action"),
        ("Alper Yılmaz da düet yaptı .",0,"action"),
        ("Alper Yılmaz ile bir ikili kurarak",0,"action"),
        ("Alper Yılmaz takside kendi kendine ' yarın döneceğim ' diyor",0,"action"),
        ("Şehir Senfoni Orkestrası , Alper Yılmaz sahneye çıktı",4,"action"),
    ]
    for sentence,j,group in yes:
        assert attachment(sentence.split(),j)[0] == group, sentence
    no = [
        ("Vergi Denetmeni M. Serdar Güleç konuştu",0),
        ("Başkan Vergi Denetmeni konuştu",1),
        ("Genel Müdür Alper Yılmaz Orkestrası konuştu",2),
        ("doktor Alper Yılmaz Mahkemesinde",1),
        ("Hedef Sevr konuştu",0), ("Nihayet Paris'te konuştu",0),
        ("Alper Yılmaz'a konuştu",0), ("Alper Yılmaz'ın kardeşi konuştu",0),
        ("Alper Yılmaz , başka biri konuştu",0), ("Alper Yılmaz geldi",0),
        ("Alper Yılmaz , ' merhaba ' diye söze girdi",0),
        ("Alper Yılmaz daireye gitti , orkestra sahneye çıktı",0),
    ]
    for sentence,j in no:
        assert not attachment(sentence.split(),j), sentence
    given, last = "Örnekad", "Örneksoy"
    paths, lookup, spellings = {}, {}, {}
    for raw in (given, last):
        options = []
        for pos in ("NOUN", "PROPN"):
            key = model.bare(raw,pos)
            lookup["ROOT",key] = len(lookup)+1
            spellings[lookup["ROOT",key]] = raw
            options.append(dict(key=key, root=model.pair.lower(raw), root_pos=pos, final_pos=pos, events=[],
                                parts=[dict(kind="ROOT",key=key,surface=raw)]))
        paths[raw] = options
    provider = SimpleNamespace(candidates=lambda s:dict(paths=paths.get(s,[]),search_complete=True))
    codec = SimpleNamespace(lookup=lookup,decode=lambda ids:"".join(spellings[j] for j in ids))

    class Initial:
        def score(self, words, index, keys):
            v = tuple(4.0 if model.pair.parse(k)[1]=="NOUN" else 0.0 for k in keys)
            return Scores(v,v,(0.0,)*len(keys))

    base = Initial()
    accept = dict(accepted=True,reason="fixture",risk_score=None,calibrated_probability=None)
    parent = SimpleNamespace(scorer=base, analyzer=provider, codec=codec, ranker=checked_ranker(base),
                             gate=SimpleNamespace(decide=lambda *args:dict(accept)))
    scorer = object.__new__(model.Scorer)
    scorer.parent, scorer.provider, scorer.codec = base, provider, codec
    ranker = model.Ranker(parent,scorer)
    words = (given,last,"konuştu")
    for i, role in enumerate(("given","surname")):
        raw, group = words[i], "action/"+role
        decision = ranker.choose(words,i,paths[raw],codec)
        w = decision[model.MARK]
        assert w["group"]==group and w["proper_id"]!=w["common_id"]
        assert decision["path"]["key"]==model.bare(raw,"PROPN") and model.pair.MARK not in decision
        for enabled in ((group,),()):
            gate = BoundGate(model.Gate(parent.gate,enabled),scorer_id="A3",a1_contract_id="A1",model_id="A2")
            assert gate.decide(raw,decision,True,True)["accepted"]==bool(enabled)
            assert not gate.decide(raw,decision,False,True)["accepted"]
            assert not gate.decide(raw,decision,True,False)["accepted"]
        assert model.MARK not in ranker.choose(words,i,paths[raw][:1],codec)
        unchanged = ranker.choose((given,last,"geldi"),i,paths[raw],codec)
        assert model.MARK not in unchanged and model.Gate(parent.gate,()).decide(raw,unchanged,True,True)==accept
    accept["accepted"] = False
    assert model.MARK not in ranker.choose(words,0,paths[given],codec)
    ok = [dict(group="action/given",role=role,outcome="correct") for role in ("fit","threshold")]
    assert calibration.policy(ok)["enabled"] == ["action/given"]
    assert not calibration.policy(ok[:1])["enabled"]
    for bad in ("wrong","unknown","unaligned"):
        assert not calibration.policy(ok+[dict(ok[1],outcome=bad)])["enabled"]
    record = ["1","Örnek","örnek","PROPN","_","Case=Nom|Number=Sing"]
    assert calibration.ud_outcome("Örnek",record)=="correct"
    assert calibration.ud_outcome("Örnek",record[:3]+["NOUN"]+record[4:])=="wrong"
    assert calibration.ud_outcome("Örnek",None)=="unaligned"
    print("P192 hazırlık denetimi geçti. Kaynak konumları, sentetik A3/A2 ve karşı örnekler doğrulandı.")
