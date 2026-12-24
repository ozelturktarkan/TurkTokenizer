"""Preparation only. No tokenizer loading, model scoring or parameter estimation."""
from collections import Counter

from context_p21 import prepare_text
from .material import DIRECT, NOMINAL, inventory, panel, verify_inputs
from .model import ADJECTIVE, GERI, NOUN, proof, window
from .report import GROUPS


def preflight():
    verify_inputs()
    cases, votes = panel()
    cal = inventory(votes)
    controls = [c for c in cases if c["group"] not in DIRECT]
    assert len(controls) == 43 and set(GROUPS) == {c["group"] for c in controls}
    assert len({(c["sid"], c["start"]) for c in cases}) == 59
    assert sum(c["source_head"][2:6] == NOMINAL for c in cases if c["group"] in DIRECT) == 14
    for c in cases:
        ctx = prepare_text(c["text"])
        by_start = {u.start: i for i, u in enumerate(ctx.units)}
        assert c["start"] in by_start
        if "head_start" in c:
            assert c["head_start"] in by_start
        hits = [i for i in range(len(ctx.units)) if window(ctx, i)]
        assert hits == ([by_start[c["start"]]] if c["group"] in DIRECT else [])
    assert Counter(v["source_head"][3] for v in votes) == {"NOUN": 14}
    assert window(prepare_text("geri vokal yaptı"), 0)
    for text in ("geri vokal, yaptı", "geri vokal\nyaptı", "geri vokalleri yaptı",
                 "geri vokal performansı", "vokal yaptı", "geri Vokal yaptı"):
        assert not window(prepare_text(text), 0)
    left = dict(route="MORPH", admission=dict(accepted=True), input_ids=[217299], start=0,
                accepted_path=dict(key=GERI))
    right = dict(left, start=11, input_ids=[1], accepted_path=dict(key='["yap","VERB",[],"VERB"]'))
    mid = dict(route="BPE", reason="P21_LOW_PATH_CONFIDENCE")
    row = dict(boundary=dict(allowed=True), search_complete=True, encodable=True,
               candidate_keys=[ADJECTIVE, NOUN], decision=dict(path=dict(key=ADJECTIVE)))
    assert proof(left, mid, right, row)[0]
    assert proof(left, mid, right, dict(row, decision=dict(path=dict(key=NOUN))))[0]
    assert not proof(dict(left, route="BPE"), mid, right, row)[0]
    assert not proof(left, mid, dict(right, route="BPE"), row)[0]
    assert not proof(left, mid, dict(right, accepted_path=dict(key='["yapım","NOUN",[],"NOUN"]')), row)[0]
    for change in (dict(search_complete=False), dict(encodable=False), dict(boundary=dict(allowed=False)),
                   dict(candidate_keys=[ADJECTIVE])):
        assert not proof(left, mid, right, dict(row, **change))[0]
    for change in (dict(route="MORPH"), dict(reason="P21_KNOWN_NAME_ROOT_AMBIGUITY")):
        assert not proof(left, dict(mid, **change), right, row)[0]
    print(f"P249 hazırlığı doğrulandı. 16 hedef, {len(controls)} kontrol, {len(votes)} ayrı TRAIN tanığı, "
          f"{cal['sentences']} CALIB cümlesi. Model yüklenmedi ve deney başlatılmadı.")
