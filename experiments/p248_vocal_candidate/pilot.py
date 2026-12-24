"""P248 paired evaluation on the fixed development panel."""
import math

from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.pilot import fit_weight, snapshot
from experiments.p242_dative_aorist.pilot import physical
from pipeline_p21 import emit
from stable_p21 import digest
from .material import (ADJ, ADJ_IDS, CONTROLS, P247, calibration_inventory, panel, parent,
                       verify_inputs)
from .model import BASE, MARK, NOUN, CandidateTokenizer, window

OUTPUTS = ("run.json", "gate.json", "witnesses.json", "decisions.json", "result.json", "SONUC.md")


def verify():
    parent.verify()
    return verify_inputs()


def load_tokenizer():
    previous = parent.load_tokenizer()
    previous.bind(P247 / "gate.json")
    result = read(P247 / "result.json")
    if (previous.a1_contract_id, previous.scorer.model_id, previous.gate.model_id) != (
            result["a1"], result["a3"], result["a2"]):
        raise ValueError("P247 model kimlikleri doğrulanamadı")
    return CandidateTokenizer(previous)


def calibrate(rt, votes, inventory, out):
    # Fit a new scoped offset against the unshifted P247 model using only
    # external TRAIN votes. Neither the six targets nor the controls enter fit.
    base = rt.frozen_gate.delegate.fitted
    training = parent.witness_scores(rt, base, votes)
    previous = read(P247 / "witnesses.json")
    for v, saved in zip(training, previous, strict=True):
        if (any(saved[k] != value for k, value in v.items() if k != "score")
                or not math.isclose(v["score"], saved["score"], abs_tol=1e-9, rel_tol=0)):
            raise ValueError("Dış tanık veya temel puanı değişti " + v["sid"])
    atomic_json(out / "witnesses.json", training)
    cfg = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.frozen_gate.model_id,
               parent_receipt=digest(P247 / "receipt.json"), preparation=digest(BASE / "preparation.json"),
               scope=MARK, calibration=inventory, training_documents=[v["document"] for v in training],
               witness_sha256=digest(out / "witnesses.json"), l2=base.model["l2"],
               weight=fit_weight(training, base.model["l2"]), threshold=base.model["threshold"],
               method="P248-specific logit offset on external TRAIN, frozen pre-offset P247 model")
    path = out / "gate.json"
    atomic_json(path, cfg)
    rt.bind(path)
    return cfg


def neighbour(i, proposals, spans):
    p, s = proposals[i], spans[i]
    d = s["proposal"]
    return dict(raw=s["raw"], start=s["start"], boundary=s["boundary"], complete=p["search_complete"],
                encodable=p["encodable"], candidates=p["candidate_keys"],
                selected=d["path"]["key"] if d else None, route=s["route"], emitted=s["input_ids"],
                reason=s["reason"], score=s["admission"]["risk_score"])


def measure(rt, case):
    ctx = prepare_text(case["text"])
    original, proposals, notes = rt.prepare(ctx)
    old_ids, before = emit(ctx, original, rt.frozen_gate, rt.codec)
    new_ids, after = emit(ctx, proposals, rt.gate, rt.codec)
    if rt.decode(old_ids) != ctx.text or rt.decode(new_ids) != ctx.text:
        raise ValueError("Cümle birebir geri çözülemedi " + case["sid"])
    i, = (n for n, s in enumerate(before) if s["start"] == case["start"] and s["raw"] == "geri")
    old, new = (snapshot(spans[i], rt.codec) for spans in (before, after))
    saved = case["p247"]
    if (any(old[k] != saved[k] for k in ("key", "ids", "route", "emitted", "reason"))
            or not math.isclose(old["score"], saved["score"], rel_tol=0, abs_tol=1e-9)):
        raise ValueError("P247 arşiv kararı uyuşmuyor " + case["sid"])
    changed = []
    for a, b in zip(before, after, strict=True):
        if physical(a) != physical(b):
            changed.append(b["start"])
        if MARK not in (b["proposal"] or {}) and (
                a["proposal"] != b["proposal"] or a["admission"] != b["admission"] or physical(a) != physical(b)):
            raise ValueError("Kapsam dışı P247 kararı değişti " + case["sid"])
    link = (after[i]["proposal"] or {}).get(MARK)
    pair = window(ctx, i)
    head = verb = None
    if pair:
        head, verb = (neighbour(n, original, before) for n in pair)
        if any(physical(before[n]) != physical(after[n]) for n in pair):
            raise ValueError("Komşu çıktısı değişti " + case["sid"])
    linked = bool(link and pair and link["head_start"] == case.get("head_start") == head["start"]
                  and link["verb_start"] == verb["start"] and link["verb_surface"] == case.get("verb")
                  and NOUN in head["candidates"] and link["alternative_key"] == NOUN
                  and rt.decode(link["alternative_ids"]) == "vokal")
    selected = new["key"] == ADJ and new["ids"] == ADJ_IDS
    accepted = selected and new["route"] == "MORPH" and new["emitted"] == ADJ_IDS
    return dict(**{k:case[k] for k in ("sid", "start", "doc", "text", "label", "group", "source_geri",
                                      "source_head", "head_start", "verb") if k in case},
                p247=old, p248=new, head=head, right=verb, note=notes[i], marked=bool(link),
                linked=linked, exact_a3=selected, exact_a2=accepted,
                base_score=after[i]["admission"].get("base_score"),
                unchanged=old_ids == new_ids and not changed and old == new,
                other_changes=[p for p in changed if p != case["start"]])


def summarize(rows, cfg, a2):
    targets = [r for r in rows if r["group"] == "no_head"]
    controls = {}
    for name, tags in CONTROLS.items():
        items = [r for r in rows if r["group"] in tags]
        controls[name] = dict(total=len(items), unchanged=sum(r["unchanged"] for r in items),
                              triggered=sum(r["marked"] for r in items))
    return dict(baseline="P185", parent="P247", a1=cfg["a1"], a3=cfg["a3"], a2=a2,
                parent_a2=cfg["parent_a2"], calibration=cfg["calibration"], threshold=cfg["threshold"],
                weight=cfg["weight"], witnesses=len(cfg["training_documents"]), targets=len(targets),
                head_candidate=sum(NOUN in r["head"]["candidates"] for r in targets),
                linked=sum(r["linked"] for r in targets), selected=sum(r["exact_a3"] for r in targets),
                accepted=sum(r["exact_a2"] for r in targets),
                linked_and_accepted=sum(r["linked"] and r["exact_a2"] for r in targets),
                accepted_without_witness=sum(r["base_score"] is not None and r["base_score"] >= cfg["threshold"]
                                             for r in targets),
                head_emitted_as_noun=sum(r["head"]["route"] == "MORPH" and r["head"]["selected"] == NOUN
                                         for r in targets),
                source_geri_disagreements=sum(r["exact_a2"] and r["source_geri"][3] != "ADJ" for r in targets),
                controls=controls, other_span_changes=sum(len(r["other_changes"]) for r in rows))


def execute(out, tick):
    cases, votes = panel()
    tick("CALIB belge ayrımı ve P247 temel modelinin yeniden kullanım koşulu")
    inventory = calibration_inventory(votes)
    tick("Donmuş P247 ve P248 A3 yükleniyor")
    rt = load_tokenizer()
    tick("P248 A2 katsayısı 12 ayrı TRAIN belgesiyle öğreniliyor")
    cfg = calibrate(rt, votes, inventory, out)
    tick("6 hedef ve 39 kontrolde tam yol, komşu kararları ve fiziksel ID karşılaştırması")
    rows = [measure(rt, case) for case in cases]
    atomic_json(out / "decisions.json", rows)
    return summarize(rows, cfg, rt.gate.model_id)
