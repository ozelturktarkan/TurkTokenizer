from collections import Counter
from itertools import groupby

from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read, records
from experiments.p241_right_aorist.pilot import snapshot
from experiments.p242_dative_aorist.pilot import physical
from pipeline_p21 import emit
from stable_p21 import digest
from training_controls.architecture_p21.gate_train import eligible, fit
from .material import BASE, CALIB, P244, PLAN, p241, panel, partitions, previous, verify_inputs
from .model import MARK, NominalTokenizer

OUTPUTS = ("run.json", "gate.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    previous.verify()
    return verify_inputs()


def calibrate(rt, cases, out, tick):
    plan, fit_docs, hold_docs = partitions(cases)
    folds = {"fit": [], "threshold": []}
    support = {f:dict(rows=0, changed=0, labeled=0, correct=0, incorrect=0) for f in folds}
    seen, hits = set(), []
    for n, (sid, block) in enumerate(groupby(records(CALIB), key=lambda r:r["id"]), 1):
        items = list(block)
        text, doc = items[0]["text"], items[0]["document"]
        ctx = prepare_text(text)
        if sid in seen or doc not in fit_docs | hold_docs or signature(ctx) != plan["context_by_id"][sid]:
            raise ValueError("CALIB kimliği veya bağlamı değişti " + sid)
        seen.add(sid)
        fold = "fit" if doc in fit_docs else "threshold"
        _, proposals, _ = rt.prepare(ctx)
        for r in items:
            u = ctx.units[r["unit"]]
            assert (doc, text, u.start, u.end, text[u.start:u.end]) == (
                r["document"], r["text"], r["start"], r["end"], r["raw"])
            p = proposals[r["unit"]]
            d = p["decision"]
            row = dict(raw=r["raw"], document=doc, decision=d, search_complete=p["search_complete"],
                       boundary=p["boundary"], encodable=p["encodable"], source_label_resolved=r["source_label_resolved"],
                       correct=bool(d and d["path"]["key"] == r["gold_key"]))
            folds[fold].append(row)
            support[fold]["rows"] += 1
            if d and MARK in d:
                s = support[fold]
                s["changed"] += 1
                if eligible(row) and row["source_label_resolved"]:
                    s["labeled"] += 1
                    s["correct" if row["correct"] else "incorrect"] += 1
                hits.append(dict(sid=sid, document=doc, start=u.start, fold=fold,
                                 label_resolved=row["source_label_resolved"], gold=r["gold_key"],
                                 chosen=d["path"]["key"], link=d[MARK]))
        if n % 500 == 0:
            tick(f"P245 A3 ve A2 kalibrasyon girdileri · {n} cümle")
    freq = rt.parent.parent.original_gate.delegate.frequencies
    cfg = fit(folds["fit"], folds["threshold"], freq, "evidence", read(p241.P240 / "gate.json")["l2"])
    assert set(cfg["fit_documents"]) == fit_docs and set(cfg["threshold_documents"]) == hold_docs
    cfg.update(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.frozen_gate.model_id,
               scope="P245_changed_paths_only", support=support, hits=hits, calibration=digest(CALIB),
               document_plan=digest(PLAN), preparation=digest(BASE / "preparation.json"))
    path = out / "gate.json"
    atomic_json(path, cfg)
    rt.bind(path)
    return cfg


def measure(rt, case):
    ctx = prepare_text(case["text"])
    orig, proposals, notes = rt.prepare(ctx)
    old_ids, before = emit(ctx, orig, rt.frozen_gate, rt.codec)
    new_ids, after = emit(ctx, proposals, rt.gate, rt.codec)
    if rt.decode(old_ids) != ctx.text or rt.decode(new_ids) != ctx.text:
        raise ValueError("P245 metni birebir geri çözemedi " + case["sid"])
    i, = (j for j,u in enumerate(ctx.units) if u.start == case["start"] and ctx.text[u.start:u.end] == "geri")
    old, new = (snapshot(spans[i], rt.codec) for spans in (before, after))
    if case["group"] == "adverb" and (old["key"],old["route"],old["emitted"]) != (
            case["expected"],"MORPH",case["ids"]):
        raise ValueError("P244 zarf kontrolü yeniden üretilemedi " + case["sid"])
    changes = []
    for j, (a, b) in enumerate(zip(before, after, strict=True)):
        if j != i and physical(a) != physical(b):
            changes.append(dict(start=b["start"], raw=b["raw"], before=a["input_ids"], after=b["input_ids"]))
    note = notes[i]
    head_match = bool(note["link"] and note["link"]["head_start"] == case.get("head_start"))
    a3_ok = new["key"] == case["expected"] and new["ids"] == case["ids"]
    a2_ok = a3_ok and new["route"] == "MORPH" and new["emitted"] == case["ids"]
    return dict(**case, p244=old, p245=new, note=note, head_match=head_match, exact_a3=a3_ok, exact_a2=a2_ok,
                changed_by_rule=bool((after[i]["proposal"] or {}).get(MARK)), other_changes=changes,
                target_preserved=physical(before[i]) == physical(after[i]),
                proposal_preserved=(old["key"],old["ids"]) == (new["key"],new["ids"]),
                sentence_preserved=(old_ids == new_ids and not changes and physical(before[i]) == physical(after[i])))


def execute(out, tick):
    cases = panel()
    tick("P244 seçicisi ve kapısı yükleniyor")
    parent, gate = previous.load_frozen()
    frozen = read(P244 / "result.json")
    assert (parent.a1_contract_id, parent.scorer.model_id, gate.model_id) == (frozen["a1"], frozen["a3"], frozen["a2"])
    rt = NominalTokenizer(parent, gate)
    tick("P245 A3 ile 24 CALIB belgesinde A2 öğrenimi ve 17 ayrı belgede eşik seçimi")
    cfg = calibrate(rt, cases, out, tick)
    tick("Dokuz isim bağı, on dört zarf ve yönelme karşı örneğinde fiziksel ID denetimi")
    rows = [measure(rt, c) for c in cases]
    atomic_json(out / "decisions.json", rows)
    targets = [r for r in rows if r["group"] == "noun"]
    controls = {}
    for group in ("adverb", "motion"):
        subset = [r for r in rows if r["group"] == group]
        controls[group] = dict(total=len(subset), emitted_same=sum(r["sentence_preserved"] for r in subset),
                               correct_accepted=sum(r["exact_a2"] for r in subset),
                               unchanged_a3=sum(r["proposal_preserved"] for r in subset),
                               links=sum(bool(r["note"]["link"]) for r in subset))
    return dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, a2=rt.gate.model_id,
                parent_a2=gate.model_id, baseline="P185", parent="P244", targets=len(targets),
                linked=sum(r["head_match"] for r in targets), selected=sum(r["exact_a3"] for r in targets),
                accepted=sum(r["exact_a2"] for r in targets),
                linked_and_accepted=sum(r["exact_a2"] and r["head_match"] for r in targets),
                new_correct=sum(r["exact_a2"] and not (r["p244"]["route"] == "MORPH"
                                and r["p244"]["emitted"] == r["ids"]) for r in targets),
                controls=controls, changed_neighbors=sum(len(r["other_changes"]) for r in rows),
                routes=dict(Counter(r["p245"]["route"] for r in targets)),
                support=cfg["support"], threshold=cfg["threshold"])
