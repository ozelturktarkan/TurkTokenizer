"""Document-balanced TRAIN fit, conservative CALIB thresholds and document sensitivity."""
from collections import Counter, defaultdict
import json

from training_controls.architecture_p21.gate_train import np, minimize, expit
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified, store_marker
from experiments.p252_agreement_gate.fit import cutoff
from stable_p21 import digest
from .material import FIT_FILES, P252, TRAIN, calibration, training
from .model import ADV, BASE, Context, FEATURES, assess, probability

L2 = .01
FAMILIES = ("other_nominal","other_non_nominal","en_nominal","en_non_nominal")


def learn(rows):
    used = [r for r in rows if r["values"] is not None]
    if len({r["status"] for r in used}) < 2:
        return None
    # Equal document mass. Repetition within a document cannot give it extra weight.
    counts = Counter(r["document"] for r in used)
    weights = np.asarray([1./(len(counts)*counts[r["document"]]) for r in used])
    x = np.asarray([r["values"] for r in used], dtype=float)
    y = np.asarray([r["status"] == "correct" for r in used], dtype=float)

    def objective(theta):
        w = theta[1:]
        z = theta[0] + x @ w
        residual = weights*(expit(z)-y)
        loss = weights @ (np.logaddexp(0.,z)-y*z) + L2*(w@w)
        return float(loss), np.r_[residual.sum(), x.T @ residual + 2*L2*w]

    fit = minimize(objective,np.zeros(1+len(FEATURES)),jac=True,method="L-BFGS-B",options={"maxiter":200})
    if not fit.success or not np.isfinite(fit.x).all():
        raise ValueError("P253 öğrenme hatası " + str(fit.message))
    return dict(weights=fit.x[1:].tolist(), bias=float(fit.x[0]), l2=L2, iterations=int(fit.nit))


def support(rows):
    return dict(rows=len(rows), docs=len({r["document"] for r in rows}),
                contexts=len({r["signature"] for r in rows}),
                counts=Counter(r["status"] for r in rows))


def enough(s):
    return min(s["docs"],s["contexts"]) >= 2


def select(evidence, rows):
    # A cutoff may only be placed after a whole correct score group.
    ranked = [r for r in rows if r["score"] is not None]
    t, stop = cutoff(ranked)
    selected = [r for r in ranked if t is not None and r["score"] >= t]
    backed = {k:support([r for r in selected if r["split"] == k]) for k in ("fit","threshold")}
    if not enough(evidence):
        reason = "train_support"
    elif not ranked:
        reason = "no_scores"
    elif t is None:
        reason = "unsafe_top"
    elif not all(enough(s) for s in backed.values()):
        reason = "calib_support"
    else:
        reason = "enabled"
    return dict(threshold=t if reason == "enabled" else None, reason=reason,
                candidate=t, first_unsafe=stop, supported_prefix=backed)


def referent(r):
    return json.loads(r["gold_key"])[-1] if r["gold_key"] else "unknown"


def summarize(rows):
    by_document = defaultdict(Counter)
    for r in rows:
        by_document[r["document"]][referent(r)] += 1
    return dict(**support(rows), roles=Counter(map(referent,rows)), by_document=dict(by_document))


def decide_groups(train, rows):
    groups, sensitivity, limits = {}, {}, {}
    for family in FAMILIES:
        tr = [r for r in train if r["family"] == family]
        positives = support([r for r in tr if r["status"] == "correct"])
        cal = [r for r in rows if r["family"] == family]
        rule = select(positives, cal)
        limits[family] = rule["threshold"]
        groups[family] = dict(train=support(tr), train_adv=positives, rule=rule,
                              **{s:support([r for r in cal if r["split"] == s]) for s in ("fit","threshold")})
        # Report what each CALIB document changes. Never use a reduced set for the gate.
        sensitivity[family] = changes = {}
        for doc in sorted({r["document"] for r in cal}):
            other = select(positives,[r for r in cal if r["document"] != doc])
            t = other["threshold"]
            held = [r for r in cal if r["document"] == doc]
            accepted = [r for r in held if t is not None and r["score"] is not None and r["score"] >= t]
            changes[doc] = dict(removed=support(held), threshold=t, reason=other["reason"],
                                changed=t != rule["threshold"], held_opened=support(accepted))
    return limits, groups, sensitivity


def freeze(rt, out, tick):
    prep = read(out / "run.json")["preparation"]
    receipt = out / "fit-receipt.json"
    if not receipt.exists():
        context = Context(rt.analyzer)
        tr_marker = out / "train-receipt.json"
        if not tr_marker.exists():
            tick("P253 · TRAIN içinde çok sözcüğünün komşuları ve kaynak türleri")
            examples, skipped = training(context)
            used = [r for r in examples if r["values"] is not None]
            if not examples:
                raise ValueError("P253 TRAIN hedefleri bulunamadı")
            atomic_json(out/"train.json",dict(model=learn(used),features=FEATURES,source=digest(TRAIN),
                        all=summarize(examples), used=summarize(used), skipped=skipped, examples=examples))
            store_marker(tr_marker,prep,[out/"train.json"])
        verified(tr_marker,prep,["train.json"])
        train = read(out/"train.json")
        tick("P253 · Arşivdeki 72 CALIB zarf önerisi ve belge etkisi")
        rows = calibration(context)
        for r in rows:
            r["score"] = probability(train["model"],r)
        limits, groups, sensitivity = decide_groups(train["examples"],rows)
        gate = dict(phase="P253",code=digest(BASE/"model.py"),preparation=prep,layers=rt.layers,
                    features=FEATURES, key=ADV, train=digest(out/"train.json"),model=train["model"],
                    thresholds=limits, calibration_source=digest(P252/"calibration.json"), production_selected=False)
        for r in rows:
            r.update(assess(gate,r))
            if r["opened"] and r["status"] != "correct":
                raise ValueError("P253 CALIB hatası")
        atomic_json(out/"calibration.json",dict(rows=rows,groups=groups,leave_one_document_out=sensitivity,
                    all=summarize(rows),opened=summarize([r for r in rows if r["opened"]])))
        atomic_json(out/"gate.json",gate)
        store_marker(receipt,prep,[out/name for name in FIT_FILES])
    verified(receipt,prep,FIT_FILES)
    tick("P253 · A2 modeli ve belge desteği kararları sabitlendi")
