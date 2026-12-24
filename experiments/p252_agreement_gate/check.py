"""Fast input/shape checks only. No tokenizer, optimization or corpus scoring."""
from a23.runtime import BoundGate
from experiments.p198_input_lm.data import records
from .fit import cutoff
from .material import TRAIN, calib_items, verify_inputs
from .model import AgreementGate, EVIDENCE, MARK, allowed


def preflight():
    verify_inputs()
    row = next(r for r in records(TRAIN) if r["decision"] and r["source_label_resolved"])
    d = row["decision"]
    assert set(EVIDENCE) <= d["context_evidence"]["features"].keys()
    assert {"path","candidate_paths","margin","model_probability"} <= d.keys()
    assert {"source_alignment","gold_key","document","correct","boundary"} <= row.keys()
    items = calib_items()
    assert len(items) == 2440
    a = dict(route="BPE", reason="P180_BPE", admission=dict(risk_score=.3))
    b = dict(route="MORPH", admission=dict(risk_score=.8))
    decision = dict(path=dict(key="x"), known_name_ambiguity=dict(veto=False),
                    context_evidence=dict(features={}))
    p = dict(decision=decision, boundary=dict(allowed=True), search_complete=True, encodable=True)
    assert allowed(p,p,a,b)
    assert not allowed(p,p,dict(a, reason="P185_HARD"),b)
    assert not allowed(p,p,dict(a, route="MORPH"),b)
    assert not allowed(p,dict(p,decision=dict(decision,path=dict(key="y"))),a,b)
    for change in (dict(search_complete=False), dict(encodable=False), dict(boundary=dict(allowed=False)),
                   dict(decision=dict(decision,known_name_ambiguity=dict(veto=True)))):
        assert not allowed(dict(p,**change),p,a,b) and not allowed(p,dict(p,**change),a,b)
    top = dict(score=.9, status="correct")
    tie = dict(score=.8, status="correct")
    assert cutoff([]) == (None,None)
    assert cutoff([top,dict(top,status="unknown")]) == (None,.9)
    assert cutoff([tie,top,dict(tie,status="wrong")]) == (.9,.8)
    assert cutoff([top,tie]) == (.8,None)

    class Stub:
        def decide(self, raw, d, done, can):
            assert MARK not in d
            return dict(accepted=False, reason="P180_BPE", risk_score=.3)
    gate = BoundGate(AgreementGate(Stub(), dict(conditional=None, threshold=None)),
                     scorer_id="stub", a1_contract_id="fixture", model_id="empty")
    marked = dict(decision, **{MARK:[0.]})
    assert gate.decide("x", marked, True, True)["reason"] == "P180_BPE" and MARK in marked
    assert gate.decide("x", marked, False, True)["reason"] == "INCOMPLETE_SEARCH"
    print("P252 hazırlığı doğrulandı. Makbuzlar, TRAIN şeması, 2.440 CALIB kaydı, belge ayrımı ve "
          "yapay karar yapıları tutarlı. Model yüklenmedi, eğitim ve ölçüm yapılmadı.")
