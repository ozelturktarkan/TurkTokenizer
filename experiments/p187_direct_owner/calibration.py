from collections import Counter

from a23.runtime import BoundGate
from boundary_p21 import boundaries
from candidates_p21 import encodable
from context_p21 import MORPH_KINDS, signature, source_view
from morphology_p21 import source_path
from experiments.p180_bulk_admission.run import P21, records, sig
from experiments.p181_path_support.run import context
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import normalized
from experiments.p187_direct_owner import model


def policy(rows):
    counts, enabled, reasons = {}, [], {}
    for group in model.GROUPS:
        c = {role: Counter(r["outcome"] for r in rows if (r["group"], r["role"]) == (group, role))
             for role in ("train", "fit", "threshold")}
        counts[group] = c
        support = c["train"] + c["fit"]
        threshold = c["threshold"]
        if support["wrong"] or support["unknown"]:
            reason = "FIT_CONFLICT"
        elif not support["correct"]:
            reason = "NO_FIT_SUPPORT"
        elif threshold["wrong"] or threshold["unknown"]:
            reason = "THRESHOLD_CONFLICT"
        elif not threshold["correct"]:
            reason = "NO_THRESHOLD_SUPPORT"
        else:
            reason = "ENABLED"
            enabled.append(group)
        reasons[group] = reason
    return dict(counts=counts, reasons=reasons, enabled=enabled)


def calibrate(parent, scorer, plan, focuses):
    ranker = model.Ranker(parent.ranker, scorer)
    probe = BoundGate(model.Gate(parent.gate.delegate, model.GROUPS), scorer_id=scorer.model_id,
                      a1_contract_id=scorer.a1_contract_id, model_id="P187-probe")
    fits, thresholds, dev = (set(plan[k+"_documents"]) for k in ("fit", "threshold", "dev"))
    external = set(plan["context_by_id"].values())
    focus_texts = {normalized(r["text"]) for r in focuses}
    # Read only text/roles here. Exclude whole documents sharing any focus text.
    blocked = set()
    for r in records(TRAIN):
        if r["document"] in fits | thresholds | dev:
            raise ValueError("TRAIN belgesi CALIB/DEV ile çakışıyor")
        if normalized(" ".join(t["raw"] for t in r["tokens"])) in focus_texts:
            blocked.add(r["document"])
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if normalized(r["text"]) in focus_texts:
            blocked.add(r["document"])
    rows = []
    seen = {}

    def observe(role, doc, sid, ctx, j, reference):
        u = ctx.units[j]
        words = ctx.words(u)
        if model.owner_position(words, u.index) is None:
            return
        raw = words[u.index]
        native = parent.analyzer.candidates(raw)
        d = ranker.choose(words, u.index, native["paths"], parent.codec)
        if not d or model.MARK not in d:
            return
        if not probe.decide(raw, d, native["search_complete"], encodable(d["path"], parent.codec))["accepted"]:
            return
        evidence = d[model.MARK]
        key = d["path"]["key"]
        outcome = "unknown" if not reference else ("correct" if key == reference else "wrong")
        location = (signature(ctx), j)
        if location in seen:
            prior = seen[location]
            if prior["role"] != role:
                raise ValueError("A2 bölümleri arasında aynı bağlam ve hedef bulundu")
            if prior["reference"] != reference:
                prior["outcome"] = "unknown"
            return
        row = dict(role=role, document=doc, id=sid, unit=j, word=raw, reference=reference,
                   selected=key, group=evidence["group"], owner=evidence["owner"], outcome=outcome)
        seen[location] = row
        rows.append(row)

    for r in records(TRAIN):
        if r["document"] in blocked or not any(model.form(t["raw"]).endswith(("ları","leri")) for t in r["tokens"]):
            continue
        ctx, _, aligned = source_view(r["tokens"])
        if signature(ctx) in external:
            continue
        bounds = boundaries(ctx)
        for j, u in enumerate(ctx.units):
            if u.kind not in MORPH_KINDS or not bounds[j]["allowed"] or model.owner_position(ctx.words(u), u.index) is None:
                continue
            tok = r["tokens"][aligned[j]] if j in aligned else None
            path = None
            if tok and tok["quality_status"] == "ORIGINAL" and tok["gold"] and tok["gold"] == tok["original_gold"]:
                path = source_path(tok["gold"])
            key = path["key"] if path and "UNSUPPORTED" not in path["key"] else None
            observe("train", r["document"], r["id"], ctx, j, key)
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        doc = r["document"]
        if doc not in fits | thresholds or sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB belge veya içerik imzası değişti")
        if doc in blocked or not r["boundary"]["allowed"]:
            continue
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        if u.kind in MORPH_KINDS:
            resolved = r["source_label_resolved"] and r["source_alignment"] == "EXACT_WORD"
            observe("fit" if doc in fits else "threshold", doc, r["id"], ctx, r["unit"], r["gold_key"] if resolved else None)
    return dict(policy(rows), excluded_overlap_documents=sorted(blocked)), rows
