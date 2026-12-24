"""Paired P248/P249 comparison. No target or control labels enter the tokenizer."""
from collections import Counter
import math

from candidates_p21 import encode_path
from context_p21 import prepare_text
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.pilot import fit_weight, snapshot
from experiments.p242_dative_aorist.pilot import physical
from pipeline_p21 import emit
from stable_p21 import digest
from .material import DIRECT, NOMINAL, P248, inventory, panel, parent, verify_inputs
from .model import ADJECTIVE, BASE, MARK, NOUN, VocalTokenizer, window

OUTPUTS = ("run.json", "gate.json", "witnesses.json", "decisions.json", "result.json", "SONUC.md")
NOUN_IDS = [68886]


def verify():
    parent.verify()
    return verify_inputs()


def load_tokenizer():
    prior = parent.load_tokenizer()
    prior.bind(P248 / "gate.json")
    saved = read(P248 / "result.json")
    if (prior.a1_contract_id, prior.scorer.model_id, prior.gate.model_id) != (
            saved["a1"], saved["a3"], saved["a2"]):
        raise ValueError("P248 model kimliği farklı")
    return VocalTokenizer(prior)


def witness_score(rt, v):
    # The external music credits are not examples of the three-word rule.
    # Obtain the logit for the noun path under the same conditional A3 ranking.
    ctx = prepare_text(v["text"])
    _, rows, notes = rt.prepare(ctx)
    j, = (i for i, u in enumerate(ctx.units) if u.start == v["start"])
    p = rows[j]
    if (notes or not p["boundary"]["allowed"] or not p["search_complete"] or not p["encodable"]
            or not p["decision"] or p["decision"]["path"]["key"] not in {ADJECTIVE, NOUN}
            or NOUN not in p["candidate_keys"]):
        raise ValueError("Tanığın A1 veya A3 koşulu sağlanmadı " + v["sid"])
    d = rt.noun_proposal(ctx, j, p)
    if not d or d["path"]["key"] != NOUN or encode_path(d["path"], rt.codec, "vokal") != NOUN_IDS:
        raise ValueError("Tanıkta yalın vokal/NOUN yolu bulunamadı " + v["sid"])
    base = rt.frozen_gate.delegate.base.decide("vokal", d, p["search_complete"], p["encodable"])
    if base["risk_score"] is None or v["source_head"][2:6] != NOMINAL:
        raise ValueError("Tanık puanı veya kaynak yolu eksik " + v["sid"])
    winner = p["decision"]["path"]["key"]
    return dict(v, original_key=winner, conditional_rerank=winner != NOUN, scored_key=NOUN,
                ids=NOUN_IDS, score=base["risk_score"], correct=True)


def calibrate(rt, votes, cal, out):
    training = [witness_score(rt, v) for v in votes]
    atomic_json(out / "witnesses.json", training)
    base = rt.frozen_gate.delegate.base.model
    cfg = dict(a1=rt.a1_contract_id, a3=rt.scorer.model_id, parent_a2=rt.frozen_gate.model_id,
               parent_receipt=digest(P248 / "receipt.json"), preparation=digest(BASE / "preparation.json"),
               scope=MARK, calibration=cal, training_documents=[v["document"] for v in training],
               witness_sha256=digest(out / "witnesses.json"), l2=base["l2"],
               conditional_reranks=sum(v["conditional_rerank"] for v in training),
               weight=fit_weight(training, base["l2"]), threshold=base["threshold"],
               method="Conditional vocal noun, one positive per external TRAIN article, pre-offset P247 base")
    path = out / "gate.json"
    atomic_json(path, cfg)
    rt.bind(path)
    return cfg


def matches(archived, current):
    for key, value in archived.items():
        if key == "score" and value is not None and current[key] is not None:
            if not math.isclose(value, current[key], rel_tol=0., abs_tol=1e-9):
                return False
        elif current[key] != value:
            return False
    return True


def measure(rt, case):
    ctx = prepare_text(case["text"])
    original, proposals, notes = rt.prepare(ctx)
    old_ids, before = emit(ctx, original, rt.frozen_gate, rt.codec)
    new_ids, after = emit(ctx, proposals, rt.gate, rt.codec)
    if rt.decode(old_ids) != ctx.text or rt.decode(new_ids) != ctx.text:
        raise ValueError("Kayıpsız geri çözme başarısız " + case["sid"])
    by_start = {s["start"]: i for i, s in enumerate(before)}
    i = by_start[case["start"]]
    left = snapshot(before[i], rt.codec)
    if "p248" in case and not matches(case["p248"], left):
        raise ValueError("Arşivdeki geri kararı farklı " + case["sid"])
    target = case["group"] in DIRECT
    changes, triggers = [], []
    same = old_ids == new_ids
    for a, b in zip(before, after, strict=True):
        marked = MARK in (b["proposal"] or {})
        if marked:
            triggers.append(b["start"])
        if physical(a) != physical(b):
            changes.append(b["start"])
        if physical(a) != physical(b) or a["proposal"] != b["proposal"] or a["admission"] != b["admission"]:
            same = False
            if not marked:
                raise ValueError("Kural dışı karar değişti " + case["sid"])
    row = {k:case[k] for k in ("group", "label", "sid", "doc", "text", "start", "head_start",
                               "source_geri", "source_head") if k in case}
    row.update(target=target, geri=left, unchanged=same, triggers=triggers, changes=changes,
               other_changes=[s for s in changes if not target or s != case["head_start"]])
    if not target:
        if "head_start" in case:
            j = by_start[case["head_start"]]
            row.update(p248=snapshot(before[j], rt.codec), p249=snapshot(after[j], rt.codec))
        return row
    j, k = window(ctx, i)
    if (not matches(case["head"], parent.neighbour(j, original, before))
            or not matches(case["right"], parent.neighbour(k, original, before))):
        raise ValueError("P248 vokal veya yap kararı farklı " + case["sid"])
    old, new = (snapshot(s[j], rt.codec) for s in (before, after))
    link = (after[j]["proposal"] or {}).get(MARK)
    linked = bool(link and link["left_start"] == before[i]["start"] and link["right_start"] == before[k]["start"])
    selected = new["key"] == NOUN and new["ids"] == NOUN_IDS
    accepted = selected and new["route"] == "MORPH" and new["emitted"] == NOUN_IDS
    if new["route"] == "MORPH" and not accepted:
        raise ValueError("P249 beklenmeyen fiziksel yol yayımladı " + case["sid"])
    neighbours = all(physical(before[n]) == physical(after[n]) for n in (i, k))
    row.update(p248=old, p249=new, right=snapshot(before[k], rt.codec), verb=before[k]["raw"],
               note=notes[j], linked=linked, selected=selected, accepted=accepted,
               neighbours_unchanged=neighbours, base_score=after[j]["admission"].get("base_score"),
               source_noun=case["source_head"][2:6] == NOMINAL,
               complete_triple=accepted and linked and neighbours)
    return row


def summarize(rows, cfg, a2):
    targets = [r for r in rows if r["target"]]
    controls = [r for r in rows if not r["target"]]
    comparisons = {}
    for tag, key in (("prior_noun", NOUN), ("prior_adjective", ADJECTIVE)):
        group = [r for r in targets if r["p248"]["key"] == key]
        comparisons[tag] = dict(total=len(group), selected=sum(r["selected"] for r in group),
                                accepted=sum(r["accepted"] for r in group),
                                source_noun_accepted=sum(r["accepted"] and r["source_noun"] for r in group))
    groups = {}
    for tag in sorted({r["group"] for r in controls}):
        group = [r for r in controls if r["group"] == tag]
        groups[tag] = dict(total=len(group), same=sum(r["unchanged"] for r in group),
                           triggered=sum(bool(r["triggers"]) for r in group))
    return dict(baseline="P185", parent="P248", a1=cfg["a1"], a3=cfg["a3"], a2=a2,
                parent_a2=cfg["parent_a2"], threshold=cfg["threshold"], weight=cfg["weight"],
                calibration=cfg["calibration"], witnesses=len(cfg["training_documents"]),
                witness_reranks=cfg["conditional_reranks"], targets=len(targets), by_previous=comparisons,
                linked=sum(r["linked"] for r in targets), selected=sum(r["selected"] for r in targets),
                accepted=sum(r["accepted"] for r in targets),
                accepted_without_witness=sum(r["base_score"] is not None and r["base_score"] >= cfg["threshold"]
                                             for r in targets),
                complete_triples=sum(r["complete_triple"] for r in targets),
                neighbours_unchanged=sum(r["neighbours_unchanged"] for r in targets),
                source_noun_total=sum(r["source_noun"] for r in targets),
                source_noun_accepted=sum(r["source_noun"] and r["accepted"] for r in targets),
                source_conflicts=[dict(label=r["label"], source=r["source_head"][3], sid=r["sid"])
                                  for r in targets if r["accepted"] and not r["source_noun"]],
                rejected_reasons=dict(Counter(r["p249"]["reason"] for r in targets if not r["accepted"])),
                controls=groups, control_total=len(controls),
                unchanged=sum(r["unchanged"] for r in controls),
                control_triggers=sum(bool(r["triggers"]) for r in controls),
                other_span_changes=sum(len(r["other_changes"]) for r in rows))


def execute(out, tick):
    cases, votes = panel()
    tick("CALIB ve 14 dış TRAIN belgesinin ayrımı denetleniyor")
    cal = inventory(votes)
    tick("Donmuş P248 ve P249 A3 yükleniyor")
    rt = load_tokenizer()
    tick("P249 A2 katsayısı yalnız dış isim tanıklarıyla öğreniliyor")
    cfg = calibrate(rt, votes, cal, out)
    tick("16 hedef ve 43 kontrol P248 ile karşılaştırılıyor")
    rows = [measure(rt, case) for case in cases]
    atomic_json(out / "decisions.json", rows)
    return summarize(rows, cfg, rt.gate.model_id)
