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
from experiments.p188_nonfinite_owner import model


def policy(rows):
    counts = {role:Counter(r["outcome"] for r in rows if r["role"] == role)
              for role in ("train","fit","threshold")}
    for name, c in (("FIT",counts["train"]+counts["fit"]), ("THRESHOLD",counts["threshold"])):
        if c["wrong"] or c["unknown"]:
            return dict(enabled=False, reason=name+"_CONFLICT", counts=counts)
        if not c["correct"]:
            return dict(enabled=False, reason="NO_"+name+"_SUPPORT", counts=counts)
    return dict(enabled=True, reason="ENABLED", counts=counts)


def calibrate(parent, scorer, plan, design):
    ranker = model.Ranker(parent.ranker,scorer)
    probe = BoundGate(model.Gate(parent.gate.delegate,True), scorer_id=scorer.model_id,
                      a1_contract_id=scorer.a1_contract_id, model_id="P188-calibration-probe")
    fit, threshold, dev = (set(plan[k+"_documents"]) for k in ("fit","threshold","dev"))
    external = set(plan["context_by_id"].values())
    excluded_docs = set(design["documents"])
    excluded_texts = {normalized(t) for t in design["texts"]}
    # Record overlaps before collecting votes, including other documents that
    # duplicate a design sentence. Evaluation labels play no role in this mask.
    for r in records(TRAIN):
        if r["document"] in fit | threshold | dev:
            raise ValueError("TRAIN belge ayrımı bozuldu")
        if normalized(" ".join(t["raw"] for t in r["tokens"])) in excluded_texts:
            excluded_docs.add(r["document"])
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        if normalized(r["text"]) in excluded_texts:
            excluded_docs.add(r["document"])
    witnesses = {}

    def observe(role, doc, sid, ctx, j, reference):
        u = ctx.units[j]
        words = ctx.words(u)
        native = parent.analyzer.candidates(words[u.index])
        d = ranker.choose(words,u.index,native["paths"],parent.codec)
        if not d or model.MARK not in d or not probe.decide(words[u.index],d,native["search_complete"],
                                                            encodable(d["path"],parent.codec))["accepted"]:
            return
        selected = d["path"]["key"]
        outcome = "unknown" if not reference else ("correct" if selected == reference else "wrong")
        location = signature(ctx), j
        if location in witnesses:
            prev = witnesses[location]
            if prev["role"] != role:
                raise ValueError("Kalibrasyon bölümlerinde yinelenen tanık")
            if prev["reference"] != reference:
                prev["outcome"] = "unknown"
            return
        witnesses[location] = dict(role=role, document=doc, id=sid, unit=j, word=words[u.index],
                                   reference=reference, selected=selected, outcome=outcome, proof=d[model.MARK])

    for r in records(TRAIN):
        if r["document"] in excluded_docs or not any(model.prior.form(t["raw"]).endswith(("malarını","melerini"))
                                                     for t in r["tokens"]):
            continue
        ctx, _, aligned = source_view(r["tokens"])
        if signature(ctx) in external:
            continue
        bounds = boundaries(ctx)
        for j,u in enumerate(ctx.units):
            if u.kind not in MORPH_KINDS or not bounds[j]["allowed"] or not model.candidate_window(ctx.words(u),u.index):
                continue
            t = r["tokens"][aligned[j]] if j in aligned else None
            path = (source_path(t["gold"]) if t and t["quality_status"] == "ORIGINAL" and t["gold"]
                    and t["gold"] == t["original_gold"] else None)
            observe("train",r["document"],r["id"],ctx,j,path["key"] if path and "UNSUPPORTED" not in path["key"] else None)
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        doc = r["document"]
        if doc not in fit | threshold or sig(r["text"]) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB belge veya metin imzası değişti")
        if doc in excluded_docs or not r["boundary"]["allowed"]:
            continue
        ctx = context(r["text"])
        u = ctx.units[r["unit"]]
        if u.kind in MORPH_KINDS and model.candidate_window(ctx.words(u),u.index):
            resolved = r["source_label_resolved"] and r["source_alignment"] == "EXACT_WORD"
            observe("fit" if doc in fit else "threshold",doc,r["id"],ctx,r["unit"],r["gold_key"] if resolved else None)
    rows = list(witnesses.values())
    return dict(policy(rows), excluded_documents=sorted(excluded_docs)), rows
