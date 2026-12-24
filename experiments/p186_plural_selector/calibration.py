from collections import Counter

from a23.runtime import BoundGate
from candidates_p21 import encodable
from context_p21 import signature, source_view
from morphology_p21 import source_path
from experiments.p180_bulk_admission.run import P21, records, sig
from experiments.p181_path_support.run import context
from experiments.p181_path_support.support import TRAIN
from experiments.p186_plural_selector import model
from boundary_p21 import boundaries


def policy(rows):
    counts, reasons, enabled = {}, {}, []
    for group in model.GROUPS:
        role_counts = {role:Counter(r["outcome"] for r in rows if r["group"] == group and r["role"] == role)
                       for role in ("train", "fit", "threshold")}
        counts[group] = role_counts
        fit = role_counts["train"] + role_counts["fit"]
        validation = role_counts["threshold"]
        if not fit["correct"]:
            reason = "NO_FIT_SUPPORT"
        elif sum(fit.values()) != fit["correct"]:
            reason = "FIT_CONFLICT"
        elif not validation["correct"]:
            reason = "NO_CALIB_SUPPORT"
        elif sum(validation.values()) != validation["correct"]:
            reason = "CALIB_CONFLICT"
        else:
            reason = "ENABLED"
            enabled.append(group)
        reasons[group] = reason
    return dict(counts=counts, reasons=reasons, enabled=enabled)


def calibrate(parent, scorer, plan):
    ranker = model.Ranker(parent.ranker, scorer)
    probe = BoundGate(model.Gate(parent.gate.delegate, model.GROUPS), scorer_id=scorer.model_id,
                      a1_contract_id=scorer.a1_contract_id, model_id="P186-calibration-eligibility")
    rows, observed = [], set()

    def observe(role, doc, sid, ctx, j, gold, resolved):
        u = ctx.units[j]
        words = ctx.words(u)
        raw = words[u.index]
        native = parent.analyzer.candidates(raw)
        d = ranker.choose(words, u.index, native["paths"], parent.codec)
        if not d or model.MARK not in d:
            return
        w = d[model.MARK]
        if not probe.decide(raw, d, native["search_complete"], encodable(d["path"], parent.codec))["accepted"]:
            return
        outcome = ("correct" if d["path"]["key"] == gold else "wrong") if resolved else "unknown"
        identity = (role, signature(ctx), j, gold, bool(resolved))
        if identity in observed:
            return
        observed.add(identity)
        rows.append(dict(role=role, document=doc, id=sid, unit=j, word=raw, key=d["path"]["key"], reference=gold,
                         group=w["owner_type"], frame=w["frame"], original=w["key"], suffix_id=w["plural_id"],
                         outcome=outcome))

    fit_docs = set(plan["fit_documents"])
    threshold_docs = set(plan["threshold_documents"])
    external_docs = fit_docs | threshold_docs | set(plan["dev_documents"])
    external_contexts = set(plan["context_by_id"].values())
    for r in records(TRAIN):
        if r["document"] in external_docs:
            raise ValueError("TRAIN ve değerlendirme belgeleri örtüşüyor")
        if not any(model.p185.p184.form(t["raw"]).endswith(("ların","lerin")) for t in r["tokens"]):
            continue
        ctx, _, aligned = source_view(r["tokens"])
        if signature(ctx) in external_contexts:
            continue
        boundary = boundaries(ctx)
        for j,t in aligned.items():
            tok, u = r["tokens"][t], ctx.units[j]
            if (not model.in_window(ctx.words(u), u.index) or not boundary[j]["allowed"] or
                    tok["quality_status"] != "ORIGINAL" or not tok["gold"] or tok["gold"] != tok["original_gold"]):
                continue
            path = source_path(tok["gold"])
            if path and "UNSUPPORTED" not in path["key"]:
                observe("train", r["document"], r["id"], ctx, j, path["key"], True)
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if r["document"] not in fit_docs | threshold_docs or sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlamı veya belge bölümü uyuşmuyor")
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        if u.index is not None and r["boundary"]["allowed"] and model.in_window(ctx.words(u), u.index):
            role = "fit" if r["document"] in fit_docs else "threshold"
            observe(role, r["document"], r["id"], ctx, r["unit"], r["gold_key"],
                    r["source_label_resolved"] and r["source_alignment"] == "EXACT_WORD")
    return policy(rows), rows
