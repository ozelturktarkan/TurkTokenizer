"""Reusable TRAIN prior, conditional CALIB fit, then a separate CALIB cutoff."""
from collections import Counter
from itertools import groupby

from training_controls.architecture_p21.gate_train import eligible, np, minimize, expit
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read, records
from experiments.p198_input_lm.run import verified, store_marker
from stable_p21 import digest
from .material import TRAIN, FIT_FILES, batches, calib_items, context_id, partitions
from .model import BASE, TABLES, FEATURES, PRIOR, inspect, prior_features, probability

TRAIN_L2 = .001
CALIB_L2 = .01


def logistic(values, labels, l2):
    if len(set(labels)) < 2:
        return None
    x, y = np.asarray(values, dtype=float), np.asarray(labels, dtype=float)
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-8] = 1.
    x = (x-mean)/scale
    if not np.isfinite(x).all():
        raise ValueError("P252 geçersiz özellik")

    def objective(theta):
        w = theta[1:]
        z = theta[0] + x @ w
        err = expit(z)-y
        loss = float(np.mean(np.logaddexp(0.,z)-y*z) + l2*(w@w))
        return loss, np.r_[err.mean(), x.T @ err/len(y) + 2*l2*w]

    fit = minimize(objective, np.zeros(1+x.shape[1]), jac=True, method="L-BFGS-B", options={"maxiter":200})
    if not fit.success or not np.isfinite(fit.x).all():
        raise ValueError("P252 öğrenme hatası " + str(fit.message))
    return dict(mean=mean.tolist(), scale=scale.tolist(), bias=float(fit.x[0]),
                weights=fit.x[1:].tolist(), l2=l2, iterations=int(fit.nit))


def train():
    docs, signatures = partitions()
    external = set(signatures.values())
    values, labels, used = [], [], set()
    skipped = 0
    for r in records(TRAIN):
        if r["document"] not in docs["train"]:
            raise ValueError("P252 TRAIN dışı kayıt")
        if not eligible(r) or not r["source_label_resolved"] or r["source_alignment"] != "EXACT_WORD":
            continue
        if context_id(r["text"]) in external:
            skipped += 1
            continue
        label = r["decision"]["path"]["key"] == r["gold_key"]
        if label != r["correct"]:
            raise ValueError("P252 TRAIN etiketi farklı")
        values.append(prior_features(r["raw"], r["decision"]))
        labels.append(label)
        used.add(r["document"])
    prior = logistic(values, labels, TRAIN_L2)
    if prior is None:
        raise ValueError("P252 TRAIN sınıfları eksik")
    return dict(source="P21 inner TRAIN", sha256=digest(TRAIN), model=prior, features=PRIOR,
                documents=sorted(used), rows=len(labels), correct=sum(labels), excluded_overlap=skipped)


def collect(rt, prior, tables, item):
    # Only raw text is passed to inference. Old P21 correctness is never the pair target.
    _, _, _, _, _, trials = inspect(rt, item["text"], prior, tables, trials_only=True)
    for i, row in trials.items():
        ref = item["refs"].get(i)
        if ref and any(ref[k] != row[k] for k in ("raw","start","end")):
            raise ValueError("P252 CALIB eşleme hatası " + item["id"])
        status = "unknown"
        if ref and ref["source_alignment"] == "EXACT_WORD" and ref["source_label_resolved"] and ref["gold_key"]:
            status = "correct" if ref["gold_key"] == row["key"] else "wrong"
        row.update(status=status, gold_key=ref["gold_key"] if ref else None,
                   alignment=ref["source_alignment"] if ref else "missing",
                   reachable=ref["reachable"] if ref else None)
    return dict(text=item["text"], id=item["id"], document=item["document"], split=item["split"],
                trials=list(trials.values()))


def cutoff(rows):
    """Retain only consecutive, fully verified top score groups. Never split ties."""
    chosen = stop = None
    for score, group in groupby(sorted(rows, key=lambda r:-r["score"]), key=lambda r:r["score"]):
        if any(r["status"] != "correct" for r in group):
            stop = score
            break
        chosen = score
    return chosen, stop


def finalize(rows):
    fit = [r for r in rows if r["split"] == "fit" and r["status"] != "unknown"]
    held = [r for r in rows if r["split"] == "threshold"]
    model = logistic([r["values"] for r in fit], [r["status"] == "correct" for r in fit], CALIB_L2)
    for r in rows:
        r["score"] = probability(model, r["values"]) if model is not None else None
    t, stop = cutoff(held) if model is not None else (None,None)
    for r in rows:
        r["opened"] = t is not None and r["score"] >= t
    stats = {}
    for split in ("fit","threshold"):
        subset = [r for r in rows if r["split"] == split]
        opened = [r for r in subset if r["opened"]]
        stats[split] = dict(total=len(subset), documents=len({r["document"] for r in subset}),
                            counts=Counter(r["status"] for r in subset), opened=len(opened),
                            opened_documents=len({r["document"] for r in opened}),
                            accepted=Counter(r["status"] for r in opened))
    if any(r["opened"] and r["status"] != "correct" for r in held):
        raise ValueError("P252 eşik ihlali")
    reason = ("fit_missing_class" if model is None else "no_threshold_examples" if not held
              else "unsafe_top_group" if t is None else "verified_prefix")
    return model, t, dict(stats=stats, first_unsafe=stop, reason=reason)


def freeze(rt, out, tick):
    prep = read(out / "run.json")["preparation"]
    receipt = out / "fit-receipt.json"
    if not receipt.exists():
        train_receipt = out / "train-receipt.json"
        if not train_receipt.exists():
            tick("P252 · TRAIN iç kaydından yol güveni öğreniliyor")
            atomic_json(out / "train.json", train())
            store_marker(train_receipt, prep, [out / "train.json"])
        verified(train_receipt, prep, ["train.json"])
        prior = read(out / "train.json")["model"]
        tables = read(TABLES)["tables"]
        tick("P252 · CALIB belge ve içerik ayrımı doğrulanıyor")
        items = calib_items()
        rows = []
        for item, _ in batches(out, tick, "CALIB", digest(train_receipt), items,
                               lambda r:collect(rt, prior, tables, r)):
            for trial in item["trials"]:
                rows.append(dict(trial, id=item["id"], document=item["document"], split=item["split"]))
        model, threshold, summary = finalize(rows)
        atomic_json(out / "calibration.json", dict(**summary, rows=rows))
        atomic_json(out / "gate.json", dict(phase="P252", preparation=prep, layers=rt.layers,
                    code=digest(BASE / "model.py"), tables=digest(TABLES), train=digest(out/"train.json"),
                    prior=prior, prior_features=PRIOR, conditional=model, features=FEATURES,
                    threshold=threshold, selection=summary, production_selected=False))
        store_marker(receipt, prep, [out / name for name in FIT_FILES])
    verified(receipt, prep, FIT_FILES)
    tick("P252 · A2 ağırlıkları ve eşiği sabitlendi")
