from collections import Counter

from candidates_p21 import encodable, encode_path
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.pilot import plan_and_verify
from experiments.p189_context_gate.pilot import P185_RUN, dev_sentences, source_state
from experiments.p191_person_pair.calibration import sentences
from experiments.p191_person_pair.pilot import targets
from experiments.p192_person_context.pilot import ARCHIVE, review_cases
from experiments.p192_person_context.run import verify as verify_sources
from pipeline_p21 import emit, propose
from stable_p21 import ROOT, digest
from . import calibration, model

BASE = model.BASE
NAMES = {"Deniz", "Kaya", "İlham"}
OUTPUTS = ["run.json", "gate.json", "evidence.json", "focus.json", "native-calib.json",
           "dev-changes.json", "result.json", "SONUC.md"]


def verify():
    manifest = BASE/"preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT/name) != expected:
            raise ValueError("P206 hazırlık girdisi değişti " + name)
    verify_sources()
    return digest(manifest)


def state(span, codec):
    d = span["proposal"]
    return dict(route=span["route"], reason=span["reason"], ids=span["input_ids"], key=d["path"]["key"] if d else None,
                selected_ids=encode_path(d["path"], codec, span["raw"]) if d and encodable(d["path"], codec) else [],
                witness=d.get(model.MARK) if d else None)


def archive_controls():
    rows = []
    for split, file in (("CALIB", "calib.json"), ("DEV", "dev-changes.json")):
        for r in read(ARCHIVE/file):
            if not ((r["word"] == "Hedef" and "Hedef Sevr" in r["text"])
                    or (r["word"] == "Vergi" and "Vergi Mahkemesi" in r["text"])):
                continue
            u = prepare_text(r["text"]).units[r["unit"]]
            rows.append(dict(id=r["id"], document=r["id"].rsplit(".", 1)[0], word=r["word"],
                             start=u.start, end=u.end, text=r["text"], kind="institution", split=split))
    if len(rows) != 2:
        raise ValueError("İki kurum/başlık kontrolü bekleniyor")
    return rows


def focus(cases, parent, probe, child):
    detail = []
    for r in cases:
        ctx = prepare_text(r["text"])
        j, = [k for k, u in enumerate(ctx.units) if (u.start, u.end) == (r["start"], r["end"])]
        arms = {}
        for name, tok in (("P185", parent), ("probe", probe), ("P206", child)):
            res = tok.analyze_sentence(r["text"])
            span = res["spans"][j]
            if (span["raw"] != r["word"] or tok.decode(res["input_ids"]) != ctx.text
                    or res["layers"] != dict(a1=tok.a1_contract_id, a2=tok.gate.model_id, a3=tok.scorer.model_id)):
                raise ValueError("Hedefte kök konumu veya katman kimliği uyuşmuyor " + r["id"])
            arms[name] = state(span, tok.codec)
        a, b = arms["P185"], arms["P206"]
        pos = r.get("pos")
        ref_id = r.get("prop" if pos == "PROPN" else "noun") if pos else None
        if pos and (a["key"] != model.pair.bare(r["word"], "NOUN") or a["ids"] != [r["noun"]] or a["route"] != "MORPH"):
            raise ValueError("P191 fiziksel taban ID’si uyuşmuyor " + r["id"])
        proper_key = model.pair.bare(r["word"], "PROPN")
        def correct_proper(arm):
            return (arm["route"] == "MORPH" and arm["key"] == proper_key and arm["ids"] == arm["selected_ids"]
                    and len(arm["ids"]) == 1 and (pos != "PROPN" or arm["ids"] == [ref_id]))
        detail.append(dict(**r, **arms, reference_id=ref_id, preserved=a == b,
                           correct_id=bool(pos and b["route"] == "MORPH" and b["ids"] == [ref_id]
                                           and b["key"] == model.pair.bare(r["word"], pos)),
                           proper_gain=int(correct_proper(b)) - int(correct_proper(a))))
    return detail


def native_calib(child):
    observations = []
    for sid, doc, text, rows in sentences("calib"):
        ctx = prepare_text(text)
        refs = {r["unit"]:r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j, row in calibration.proposals(child, ctx):
            r = refs.get(j)
            if r and (r["start"], r["end"], r["raw"]) != (ctx.units[j].start, ctx.units[j].end, row["word"]):
                raise ValueError("CALIB hedefi hizasız " + sid)
            ref = r["gold_key"] if r and r["source_label_resolved"] else None
            observations.append(dict(**row, document=doc, id=sid, unit=j, text=text, reference=ref,
                                     outcome=calibration.outcome(row["key"], ref)))
    return observations


def regression(parent, child, plan, tick):
    totals = {name:Counter() for name in ("P185", "P206")}
    controls = {(r["id"], r["unit"]):r for r in read(P185_RUN/"decisions.json")["dev"]}
    kept, changes, losses = set(), [], Counter()
    for n, (sid, rows, ctx) in enumerate(dev_sentences(plan), 1):
        original = propose(ctx, parent.ranker, parent.analyzer, parent.codec)
        revised = dict(original)
        for j, p in original.items():
            u, old = ctx.units[j], p["decision"]
            raw = ctx.text[u.start:u.end]
            if (not child.scorer.enabled or not old or not model.pair.title(raw)
                    or old["path"]["key"] != model.pair.bare(raw, "NOUN")):
                continue
            words = ctx.words(u)
            if child.scorer.witness(words, u.index):
                paths = parent.analyzer.candidates(raw)["paths"]
                new = child.ranker.update(words, u.index, paths, child.codec, old)
                if new is not old:
                    revised[j] = dict(p, decision=new, encodable=encodable(new["path"], child.codec))
        _, a = emit(ctx, original, parent.gate, parent.codec)
        _, b = emit(ctx, revised, child.gate, child.codec)
        refs = {r["unit"]:r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j, (left, right) in enumerate(zip(a, b, strict=True)):
            old, new = state(left, parent.codec), state(right, child.codec)
            at = (sid, j)
            if at in controls:
                c = controls[at]
                if (old["ids"], old["reason"]) != (c["P185_ids"], c["P185_reason"]):
                    raise ValueError("P185 koruma makbuzu uyuşmuyor")
                if old == new:
                    kept.add(at)
            if old == new:
                continue
            w = new["witness"]
            if old["route"] == new["route"] == "BPE" and old["reason"] == new["reason"] and old["ids"] == new["ids"]:
                continue
            if (not w or old["route"] != "MORPH" or new["route"] != "MORPH"
                    or (old["key"], old["ids"]) != (w["common"], [w["common_id"]])
                    or (new["key"], new["ids"]) != (w["proper"], [w["proper_id"]])):
                raise ValueError("İzin verilen iki fiziksel kök dışında çıktı değişti " + sid)
            ref = refs.get(j)
            outcome = source_state(ref, b)[0] if ref else "unaligned"
            losses["bad_publication"] += int(outcome != "correct")
            changes.append(dict(id=sid, unit=j, word=left["raw"], text=ctx.text, P185=old, P206=new,
                                reference=ref["gold_key"] if ref else None, outcome=outcome))
        for r in rows:
            before, after = source_state(r, a), source_state(r, b)
            for arm, (label, partial) in (("P185", before), ("P206", after)):
                totals[arm].update({label:1, "words":1, "partial_morph":int(partial)})
            losses["correct_lost"] += int(before[0] == "correct" and after[0] != "correct")
            losses["new_partial"] += int(after[1] and not before[1])
        if n % 250 == 0:
            tick(f"DEV · {n} cümle")
    if totals["P185"] != Counter(read(P185_RUN/"result.json")["source"]["P185"]) or len(controls) != 4:
        raise ValueError("P185 taban sayımı uyuşmuyor")
    return dict(source=totals, kept=len(kept), losses=losses), changes


def execute(out, tick):
    cases, reviews, plan = targets(), review_cases(), plan_and_verify()
    controls = archive_controls()
    parent = model.p185.tokenizer()
    baseline = read(P185_RUN/"result.json")
    if (parent.a1_contract_id, parent.scorer.model_id, parent.gate.model_id) != (
            baseline["a1"], baseline["a3"], baseline["gate"]):
        raise ValueError("P185 katman makbuzu uyuşmuyor")
    probe = model.bind(parent, model.GROUPS, "P206-PROBE")
    tick("TRAIN belge ayrımı ve aday yollarından A2 kalibrasyonu")
    cfg, evidence = calibration.calibrate(probe, plan, cases+reviews+controls, tick)
    atomic_json(out/"evidence.json", evidence)
    cfg.update(evidence=digest(out/"evidence.json"), a1=parent.a1_contract_id, parent_a2=parent.gate.model_id,
               a3=model.Scorer(parent, cfg["enabled"]).model_id, calibration=digest(BASE/"calibration.py"))
    atomic_json(out/"gate.json", cfg)
    frozen = digest(out/"gate.json")
    child = model.from_gate(parent, out/"gate.json")
    tick("Kişi, cins isim ve kurum kontrolleri")
    detail = focus(cases+reviews+controls, parent, probe, child)
    atomic_json(out/"focus.json", detail)
    tick("Sabit kapıyla CALIB ve tam DEV karşılaştırması")
    official = native_calib(child)
    atomic_json(out/"native-calib.json", official)
    reg, changes = regression(parent, child, plan, tick)
    atomic_json(out/"dev-changes.json", changes)
    if digest(out/"gate.json") != frozen:
        raise ValueError("Ölçüm sırasında A2 değişti")
    primary = [r for r in detail if r["word"] in NAMES and r.get("pos") == "PROPN"]
    common = [r for r in detail if r.get("pos") == "NOUN"]
    counters = [r for r in detail if r.get("kind") in {"abstain", "institution"}]
    if (len(primary), len(common), len(counters)) != (3, 10, 9):
        raise ValueError("Kişi ve karşı örnek paydaları değişti")
    gains = sum(r["correct_id"] for r in primary)
    safe_common = sum(r["preserved"] and r["correct_id"] for r in common)
    safe_counter = sum(r["preserved"] for r in counters)
    unsafe = sum(not r["accepted"] or r["outcome"] != "correct" for r in official)
    safe = (safe_common == 10 and safe_counter == 9 and unsafe == 0 and reg["kept"] == 4
            and not any(reg["losses"].values()) and all(r["proper_gain"] >= 0 for r in detail
                if r.get("kind") == "confirmed" or r.get("pos") == "PROPN"))
    return dict(primary=primary, gains=gains, safe_common=safe_common, safe_counter=safe_counter,
                safe=safe, all_three_fixed=safe and gains == 3, enabled=cfg["enabled"], groups=cfg["groups"],
                native_unsafe=unsafe, native_changes=len(official), regression=reg, dev_changes=len(changes),
                a1=child.a1_contract_id, a3=child.scorer.model_id, a2=child.gate.model_id)
