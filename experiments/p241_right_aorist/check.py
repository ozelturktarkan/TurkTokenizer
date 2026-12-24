"""Check immutable sources, archived pair shapes and synthetic safety cases only."""
import json
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read
from .model import Gate, MARK, P240, matching_paths, parent, shift, surface_pairs, witness
from .pilot import AUDIT, CONTROLS, TARGETS, calibration_documents, family, fit_weight, verify


def preflight():
    verify()
    plan = read(parent.GATE_PLAN)
    fit, hold = calibration_documents(plan, read(P240 / "gate.json"))
    print(f"Belge ayrımı doğrulandı. {plan['train_documents']} ana TRAIN belgesi, "
          f"{len(fit)} CALIB öğrenme belgesi, {len(hold)} ayrı eşik belgesi.")
    rows = read(AUDIT)["positions"]
    assert len(rows) == len({(r["sid"],r["p"]) for r in rows}) == 44
    assert [sum(family(r) == name for r in rows) for name in CONTROLS] == [4, 6]
    assert {r["sid"] for r in rows if r["sid"] in TARGETS} == set(TARGETS)
    for row in rows:
        left, right = row["left"], row["right"]
        ctx = prepare_text(row["text"])
        assert (row["p"], row["q"]) in {(ctx.units[i].start, ctx.units[j].start) for i,j in surface_pairs(ctx)}
        a = dict(proposal=dict(path=dict(key=left["key"])), admission=dict(risk_score=left["score"]))
        b = dict(route="MORPH" if right["accepted"] else "BPE", start=row["q"], input_ids=right["ids"],
                 admission=dict(accepted=right["accepted"], risk_score=right["score"]), accepted_path=dict(key=right["key"]))
        assert bool(witness(a, b)) == row["both_selected_right_accepted"]
        assert witness(a, dict(b, route="BPE", accepted_path=None)) is None
    for text in ("gelir, gelmez", "gelir\ngelmez", "gelir hiç gelmez"):
        assert not list(surface_pairs(prepare_text(text)))
    assert len(list(surface_pairs(prepare_text("gelir\tgelmez")))) == 1
    sample = next(r for r in rows if r["sid"] == TARGETS[0])
    left, right = sample["left"]["key"], sample["right"]["key"]
    assert matching_paths(left, right)
    key = json.loads(right)
    key[2].insert(0, ["VOICE_PASS", "-"])
    assert not matching_paths(left, json.dumps(key))
    class Fixed:
        def decide(self, raw, decision, done, can):
            return dict(accepted=False, risk_score=.8 if can else None, threshold=.9, reason="base")
    gate = Gate(Fixed(), 2.)
    decision = dict(path=dict(key=left))
    marked = dict(decision, **{MARK:dict(left_key=left)})
    assert gate.decide("örnek", marked, True, True)["accepted"]
    assert not gate.decide("örnek", decision, True, True)["accepted"]
    assert not gate.decide("örnek", marked, True, False)["accepted"]
    assert fit_weight([], .001) == 0. and shift(.8, 0.) == .8
    assert fit_weight([dict(score=.8,correct=True)], .001) > 0.
    assert fit_weight([dict(score=.8,correct=False)], .001) < 0.
    print("P241 hazırlığı doğrulandı. 44 kayıt, üç hedef, 4 olur olmaz ve 6 ister istemez kontrolü. "
          "Kaynak makbuzları, yol eşlemesi ve kapının sentetik kontrolleri geçti.")
