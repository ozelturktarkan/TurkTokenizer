from types import SimpleNamespace

from a23.runtime import Scores
from confidence_p21 import gate_features
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read, records
from .model import DATIVES, FINITE, INCOME, MARK, LinkScorer, ScopedGate, link, p241, with_gate_evidence
from .pilot import panel, partitions, verify


def preflight():
    verify()
    rows = panel()
    plan, fit_docs, hold_docs = partitions(rows)
    for row in rows:
        flag = row["group"] == "target"
        if row["group"] == "income":
            assert row["ids"] == [216933] and row["p241_route"] == "MORPH"
        if flag:
            assert row["prev_surface"] in ("göreve", "iktidara") and row["verb_available"]
        assert row["text"][row["start"]:].split()[0].strip(",") == row["surface"]
    sample = next(records(p241.parent.CALIB))
    assert sample["document"] in fit_docs | hold_docs and sample["id"] in plan["context_by_id"]
    assert {"gold_key","unit","raw","source_label_resolved","boundary"} <= sample.keys()
    neg = '["gel","VERB",[["POLARITY_NEG","-"],["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"]'
    def span(raw, key):
        return dict(raw=raw, route="MORPH", admission={"accepted": True}, start=0,
                    accepted_path={"key":key}, input_ids=[1])
    def proof(text, dat, negative, allow=True):
        ctx = prepare_text(text)
        source = [None] * len(ctx.units)
        for i,u in enumerate(ctx.units):
            raw = text[u.start:u.end]
            if raw in ("göreve","iktidara","hazineye"):
                source[i] = span(raw, dat)
            elif raw == "gelir":
                source[i] = span(raw, INCOME)
            elif raw == "gelmez":
                source[i] = span(raw, negative)
                if not allow:
                    source[i]["route"] = "BPE"
            else:
                source[i] = dict(raw=raw, route="BPE")
        return any(link(ctx, i, j, source) for i,j in p241.surface_pairs(ctx))
    dat = next(iter(DATIVES))
    assert proof("göreve gelir gelmez", dat, neg)
    assert not proof("göreve gelir gelmez", dat, neg, False)
    assert not proof("göreve gelir gelmez", dat, INCOME)
    assert not proof("göreve\ngelir gelmez", dat, neg)
    assert not proof("göreve gelir, gelmez", dat, neg)
    assert not proof("hazineye gelir gelmez", '["hazine","NOUN",[["CASE_DAT","-"]],"NOUN"]', neg)
    base = SimpleNamespace(a1_contract_id="check", model_id="test",
                           score=lambda *_: Scores((4., 1.), (3., 2.), (1., -1.)))
    scorer = LinkScorer(base, "frozen-test-gate")
    words = ("göreve", "gelir", "gelmez")
    args = words, 1, (INCOME, FINITE)
    assert scorer.score(*args) == base.score(*args)
    token = scorer.active.set((words,1))
    try:
        changed = scorer.score(*args)
        assert changed.total[1] > changed.total[0] and changed.local == (3., 2.)
        assert changed.total[1] - changed.total[0] < 1e-12
    finally:
        scorer.active.reset(token)
    assert scorer.score(*args) == base.score(*args)
    d = sample["decision"]
    updated = with_gate_evidence(d, {"left_key":d["path"]["key"]}, {"test":True})
    fs = gate_features(sample["raw"], updated, {"words":{}, "paths":{}}, "evidence")
    assert fs["ev_p242_right_accepted"] == fs["ev_p242_dative_link"] == 1 and MARK not in d
    original = SimpleNamespace(decide=lambda *_:"P241")
    new = SimpleNamespace(decide=lambda *_:"P242")
    scoped = ScopedGate(original, new)
    assert scoped.decide("gelir", d, True, True) == "P241"
    assert scoped.decide("gelir", updated, True, True) == "P242"
    print("P242 hazırlığı doğrulandı. 4 hedef, 6 gelir/NOUN, 6 ister istemez ve 2 bağsız kontrol. "
          "24/17 belge ayrımı, kaynak makbuzları ve sentetik A3/A2 kontrolleri geçti.")
