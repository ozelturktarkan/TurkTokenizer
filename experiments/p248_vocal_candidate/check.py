"""Structural checks only. No model, inference, gate fitting or run directory."""
from types import SimpleNamespace

from context_p21 import prepare_text
from .material import calibration_inventory, panel, verify_inputs
from .model import NOUN, attachment, window


def synthetic(text="geri vokal yaptı", *, head='["vokal","ADJ",[],"ADJ"]',
              verb='["yap","VERB",[["TAM_PAST","-"]],"VERB"]', allowed=True, complete=True,
              keys=(NOUN,), can_encode=True, prior="no_surface_noun_head"):
    ctx = prepare_text(text)
    i, = (idx for idx, u in enumerate(ctx.units) if text[u.start:u.end] == "geri")
    pair = window(ctx, i)
    if not pair:
        return None
    j, k = pair

    def row(key):
        return dict(decision={"path": {"key": key}}, boundary={"allowed": True},
                    encodable=True, search_complete=True)

    rows = {i: row('["geri","ADV",[],"ADV"]'), j: row(head), k: row(verb)}
    rows[j].update(candidate_keys=keys, boundary={"allowed": allowed}, search_complete=complete)
    part = {"kind": "ROOT", "key": "mock"}
    path = {"key": NOUN, "parts": [part]}
    analyzer = SimpleNamespace(candidates=lambda word: dict(search_complete=True, paths=[path]))
    codec = SimpleNamespace(lookup={("ROOT", "mock"): 123} if can_encode else {}, decode=lambda ids: "vokal")
    return attachment(ctx, i, rows, prior, analyzer, codec)[0]


def preflight():
    verify_inputs()
    cases, votes = panel()
    inventory = calibration_inventory(votes)
    assert synthetic()["alternative_ids"] == [123]
    assert synthetic("geri\tvokal yapmasıyla", verb='["yap","VERB",[["VN_MA","-"]],"NOUN"]')
    for text in ("geri vokal, yaptı", "geri vokal\nyaptı", "geri vokalleri yaptı",
                 "geri Vokal yaptı", "geri vokal sonra yaptı", "gerisin geri vokal yaptı"):
        assert not synthetic(text)
    assert not synthetic(head=NOUN)
    assert not synthetic(keys=())
    assert not synthetic(allowed=False)
    assert not synthetic(complete=False)
    assert not synthetic(can_encode=False)
    assert not synthetic(prior="attached")
    assert not synthetic("geri vokal yapımı", verb='["yapım","NOUN",[],"NOUN"]')
    assert not synthetic("geri vokal yaptırdı", verb='["yap","VERB",[["DERIV_CAUS","-"]],"VERB"]')
    print(f"P248 hazırlığı doğrulandı. {len(cases)} konum, {len(votes)} tanık, "
          f"{inventory['sentences']} CALIB cümlesi. Arşiv ve sentetik yapı denetimleri geçti.")
