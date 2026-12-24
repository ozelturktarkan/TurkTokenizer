from collections import Counter
from functools import lru_cache

from candidates_p21 import encodable
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read, records
from experiments.p227_draw_witness.pilot import CALIB, FREQ, PLAN, calib_contexts
from stable_p21 import digest
from training_controls.architecture_p21.gate_train import eligible, fit
from .model import BASE, MARK, bind, preceding_sentence


def previous_text(doc, sid, texts):
    prefix, number = sid.rsplit(".", 1)
    if prefix != doc or not number.isdecimal():
        raise ValueError("CALIB belge/cümle kimliği uyuşmuyor: " + sid)
    return texts.get((doc, f"{doc}.{int(number) - 1}"), "")


def calibrate(child, parent, panel, out, tick):
    reserved = [dict(document=c["document"], text=c["preceding"], following="")
                for c in panel if c.get("preceding")]
    fit_docs, texts = calib_contexts([*panel, *reserved])
    groups = {"fit": [], "threshold": []}
    support = {group: Counter() for group in groups}
    native_for = lru_cache(maxsize=1024)(child.analyzer.candidates)
    context_for = lru_cache(maxsize=64)(prepare_text)
    for i, row in enumerate(records(CALIB), 1):
        ctx = context_for(row["text"])
        unit = ctx.units[row["unit"]]
        raw = row["raw"]
        assert (unit.start, unit.end, ctx.text[unit.start:unit.end]) == (row["start"], row["end"], raw)
        native = native_for(raw)
        prior = previous_text(row["document"], row["id"], texts)
        with preceding_sentence(prior):
            decision = child.ranker.choose(ctx.words(unit), unit.index, native["paths"], child.codec)
        row.update(decision=decision, search_complete=native["search_complete"],
                   encodable=bool(decision and encodable(decision["path"], child.codec)),
                   correct=bool(decision and decision["path"]["key"] == row["gold_key"]))
        group = "fit" if row["document"] in fit_docs else "threshold"
        counts = support[group]
        counts["rows"] += 1
        counts["rows_with_previous"] += int(bool(prior))
        if decision and decision.get(MARK):
            counts["changed"] += 1
            if eligible(row) and row["source_label_resolved"]:
                counts["changed_labeled_eligible"] += 1
                counts["changed_correct"] += int(row["correct"])
        if decision:
            row["decision"] = {k: v for k, v in decision.items() if k != "p181_support_decisions"}
        groups[group].append(row)
        if i % 5000 == 0:
            tick(f"CALIB · {i} konum")
    freq = read(FREQ)
    cfg = fit(groups["fit"], groups["threshold"], freq, "evidence", 0.001)
    cfg.update(a1=child.a1_contract_id, a3=child.scorer.model_id, parent_gate=parent.gate.model_id,
               scope="P233_changed_paths_only", calibration=digest(CALIB), plan=digest(PLAN),
               preparation=digest(BASE / "preparation.json"), support=support)
    path = out / "gate.json"
    atomic_json(path, cfg)
    bind(child, parent, cfg, freq, path)
    return cfg
