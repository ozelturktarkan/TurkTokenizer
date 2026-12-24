import json
from collections import Counter

from a23.runtime import BoundGate
from context_p21 import MORPH_KINDS, prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.pilot import snapshot
from experiments.p242_dative_aorist import model as p242
from pipeline_p21 import emit
from stable_p21 import digest
from .material import BASE, P243, panel, previous, verify_inputs
from .model import comma_offsets, proposals

OUTPUTS = ("run.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def load_frozen():
    parent = p242.p241.PairTokenizer(p242.p241.load_parent(), p242.P241_RUN / "gate.json")
    rt = p242.DativeTokenizer(parent)
    rt.bind(previous.P242 / "gate.json")
    path = P243 / "gate.json"
    gate = BoundGate(previous.WitnessGate(rt.gate, read(path)), scorer_id=rt.scorer.model_id,
                     a1_contract_id=rt.a1_contract_id, model_id="P243-A2:" + digest(path))
    result = read(P243 / "result.json")
    if (rt.a1_contract_id, rt.scorer.model_id, gate.model_id) != (result["a1"], result["a3"], result["a2"]):
        raise ValueError("P243 bileşen kimlikleri uyuşmuyor")
    return rt, gate


def inspect_span(span, codec):
    out = snapshot(span, codec)
    return dict(out, boundary=span["boundary"], threshold=span["admission"].get("threshold"),
                linked=previous.linked(span["proposal"]))


def accepted_path(s, key, ids):
    return s["route"] == "MORPH" and json.loads(s["key"]) == key and s["emitted"] == ids


def measure(rt, gate, case):
    ctx = prepare_text(case["text"])
    offsets = comma_offsets(ctx)
    _, original = rt.prepare(ctx)
    old_ids, old = emit(ctx, original, gate, rt.codec)
    new_ids, new = emit(ctx, proposals(rt, ctx, offsets), gate, rt.codec)
    if rt.decode(old_ids) != ctx.text or rt.decode(new_ids) != ctx.text:
        raise ValueError("Özgün cümle geri çözülemedi")
    changes, commas = [], []
    for u, a, b in zip(ctx.units, old, new, strict=True):
        if not ((a["start"], a["end"], a["raw"]) == (b["start"], b["end"], b["raw"])
                == (u.start, u.end, ctx.text[u.start:u.end])):
            raise ValueError("Özgün metin aralığı değişti")
        changed = (a["route"], a["input_ids"]) != (b["route"], b["input_ids"])
        if u.kind not in MORPH_KINDS and changed:
            raise ValueError("Noktalama, korunan aralık veya boşluk ID’si değişti")
        if a["raw"] == ",":
            commas.append(dict(start=u.start, ids=b["input_ids"], separator=u.start in offsets))
        if changed:
            changes.append(dict(start=u.start, raw=a["raw"], before=a["input_ids"], after=b["input_ids"],
                                route_before=a["route"], route_after=b["route"],
                                boundary_before=a["boundary"]["reason"], boundary_after=b["boundary"]["reason"]))
    i, = (i for i,s in enumerate(old) if s["start"] == case["start"] and s["raw"] == case["raw"])
    a, b = (inspect_span(spans[i], rt.codec) for spans in (old, new))
    if (a["route"], a["emitted"]) != (case["baseline_route"], case["baseline_ids"]):
        raise ValueError("P243 arşiv kararı yeniden üretilemedi " + case["sid"])
    outcome = dict(sid=case["sid"], text=ctx.text, raw=case["raw"], start=case["start"], group=case["group"],
                   reference=case["reference"], p243=a, p244=b, changes=changes, commas=commas,
                   roundtrip=True, input_ids_p243=old_ids, input_ids_p244=new_ids)
    if case["group"] == "chandrika":
        prev, right = (inspect_span(new[j], rt.codec) for j in (i-2, i+2))
        assert new[i-2]["raw"] == "göreve" and new[i+2]["raw"] == "gelmez"
        outcome.update(dative_before=inspect_span(old[i-2], rt.codec), dative_after=prev, negative_after=right,
                       dative_ok=accepted_path(prev, ["görev","NOUN",[["CASE_DAT","-"]],"NOUN"], [218385,223482]),
                       verb_ok=b["linked"] and accepted_path(b, case["expected_key"], case["expected_ids"]))
    else:
        if (a["ids"] != case["expected_ids"] or (json.loads(a["key"]) if a["key"] else None) != case["expected_key"]
                or a["reason"] != "P20_UNRESOLVED_ORTHOGRAPHIC_GROUP"):
            raise ValueError("P243 aday yolu veya sınır kararı arşivle uyuşmuyor " + case["sid"])
        outcome["same_as_spaced_target"] = (b["route"], b["emitted"]) == (
            case["spaced"]["route"], case["spaced"]["ids"])
        if case["group"] == "confirmed":
            outcome["opened"] = (a["route"] == "BPE" and b["boundary"]["allowed"]
                                 and accepted_path(b, case["expected_key"], case["expected_ids"]))
        if case["group"] == "second_gate_rejection":
            outcome["threshold_reject"] = (b["boundary"]["allowed"] and b["route"] == "BPE"
                                           and b["emitted"] == a["emitted"] and b["key"] == a["key"]
                                           and b["score"] is not None and b["threshold"] is not None
                                           and b["score"] < b["threshold"] and b["reason"] == "P21_LOW_PATH_CONFIDENCE")
    return outcome


def execute(out, tick):
    cases = panel()
    tick("Donmuş P243 seçicisi ve kapısı yükleniyor")
    rt, gate = load_frozen()
    rows = []
    for case in cases:
        tick("Özgün metin, virgül ve fiziksel ID karşılaştırması · " + case["raw"])
        rows.append(measure(rt, gate, case))
    atomic_json(out / "decisions.json", rows)
    targets = [r for r in rows if r["group"] == "confirmed"]
    ch, = (r for r in rows if r["group"] == "chandrika")
    control, = (r for r in rows if r["group"] == "second_gate_rejection")
    other = Counter(r["group"] for r in rows if r["group"] not in {"confirmed","chandrika","second_gate_rejection"}
                    and r["p243"]["route"] == "BPE" and r["p244"]["route"] == "MORPH")
    other_changes = Counter()
    for r in rows:
        marked = {r["start"]}
        if r["group"] == "chandrika":
            marked.add(r["start"] - len("göreve "))
        other_changes.update(c["route_before"] + " → " + c["route_after"]
                             for c in r["changes"] if c["start"] not in marked)
    return dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, a2=gate.model_id, baseline="P185",
                parent="P243", boundary_sha256=digest(BASE / "model.py"), sentences=len(rows),
                roundtrips=sum(r["roundtrip"] for r in rows), checked_commas=sum(len(r["commas"]) for r in rows),
                targets=len(targets), opened=sum(r["opened"] for r in targets),
                chandrika_dative=ch["dative_ok"], chandrika_verb=ch["verb_ok"],
                tuketim_bpe=control["threshold_reject"], other_target_openings=dict(other),
                changes_outside_marked_words=dict(other_changes))
