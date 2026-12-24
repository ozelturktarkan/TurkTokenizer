"""Fit a new two-channel A2 on CALIB documents and freeze it before DEV."""
from collections import Counter
from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, records, sig
from experiments.p181_path_support.run import context
from experiments.p182_object_scope.training import normalized
from experiments.p193_structural.learn import Eligible, fit_weights, overlap, threshold
from experiments.p195_chain_selector import model


def fit_channel(rows):
    fit = [r for r in rows if r["role"] == "fit"]
    held = [r for r in rows if r["role"] == "threshold"]
    weights = fit_weights(fit)
    cut, count = threshold(held, weights)
    return dict(weights=weights or [], cut=cut, threshold_accepts=count,
                status="open" if cut is not None else "insufficient_fit" if weights is None else "no_safe_threshold",
                fit=Counter(r["outcome"] for r in fit), threshold=Counter(r["outcome"] for r in held),
                fit_docs=len({r["document"] for r in fit}), threshold_docs=len({r["document"] for r in held}))


def calibrate(parent, scorer, plan, blocked, out, tick):
    rank = model.Ranker(parent, scorer)
    probe = BoundGate(Eligible(), scorer_id=scorer.model_id, a1_contract_id=parent.a1_contract_id,
                      model_id="P195-eligibility")
    roles = {d:k for k in ("fit","threshold") for d in plan[k+"_documents"]}
    groups = {k:[] for k in model.CHANNELS}
    seen = set()
    for n,r in enumerate(records(P21/"calib-aligned-units.jsonl.gz"), 1):
        if n%10000 == 0:
            tick(f"CALIB {n} birim")
        raw, text, j = r["raw"], r["text"], r["unit"]
        if sig(text) != plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB belge imzası uyuşmuyor")
        role = roles[r["document"]]
        if (not raw.isalpha() or not raw.islower() or not r["boundary"]["allowed"] or
                not r["search_complete"] or normalized(text) in blocked):
            continue
        native = parent.analyzer.candidates(raw)
        if not model.scope(raw, native["paths"]):
            continue
        ctx = context(text)
        u = ctx.units[j]
        words = ctx.words(u)
        if (raw, r["start"], r["end"], True) != (words[u.index], u.start, u.end, native["search_complete"]):
            raise ValueError("CALIB sözcük hizası uyuşmuyor")
        d = rank.choose(words, u.index, native["paths"], parent.codec)
        if not d or model.MARK not in d or not probe.decide(raw,d,True,encodable(d["path"],parent.codec))["accepted"]:
            continue
        gold = r["gold_key"]
        if role == "fit" and model.proper(gold):
            continue
        exact = r["source_alignment"] == "EXACT_WORD" and r["source_label_resolved"]
        key = d["path"]["key"]
        outcome = ("correct" if key == gold else "wrong") if exact else "unknown"
        # Same sentence/unit contributes at most once per role and distinct reference.
        locator = role, normalized(text), u.start, u.end, exact, gold
        if locator in seen:
            continue
        seen.add(locator)
        w = d[model.MARK]
        groups[w["channel"]].append(dict(role=role, id=r["id"], unit=j, document=r["document"],
                                    root=model.parse(key)[0], old_key=w["old_key"], selected=key,
                                    reference=gold, outcome=outcome, x=w["x"]))
    cfg = dict(model.identity(parent,scorer), channels={k:fit_channel(rows) for k,rows in groups.items()})
    atomic_json(out/"calibration.json", groups)
    atomic_json(out/"gate.json", cfg)
    return cfg
