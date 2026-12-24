"""Five held-out TRAIN folds for cutoff selection. The final P253 weights stay frozen."""
from collections import Counter
from itertools import groupby
import math
from statistics import median

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import store_marker, verified
from experiments.p253_cok_context.fit import FAMILIES, enough, learn, support
from experiments.p253_cok_context.model import assess, probability
from stable_p21 import digest
from .material import FIT_FILES, N_FOLDS, P253, assign_folds, shared_rows, split_fold, training_rows
from .model import BASE, validate_limits


def crossfit(out, prep, tick):
    marker = out/"crossfit-receipt.json"
    path = out/"crossfit.json"
    if not marker.exists():
        rows = training_rows()
        assignment = assign_folds(rows)
        scored, folds = [], []
        folder = out/"folds"
        folder.mkdir(exist_ok=True)
        for fold in range(N_FOLDS):
            fit, held = split_fold(rows,assignment,fold)
            data = folder/f"fold-{fold+1}.json"
            seal = folder/f"fold-{fold+1}.receipt.json"
            if not seal.exists():
                tick(f"P254 · TRAIN {fold+1}/{N_FOLDS} · {len(fit)} öğrenme, {len(held)} dışarıda")
                model = learn(fit)
                if model is None:
                    raise ValueError("P254 TRAIN bölümünde iki sınıf gerekli")
                scores = [probability(model,r) for r in held]
                atomic_json(data,dict(fold=fold,model=model,fit=support(fit),held=support(held),
                            held_docs=sorted({r["document"] for r in held}),scores=scores))
                store_marker(seal,prep,[data])
            verified(seal,prep,[data.name])
            part = read(data)
            if (part["fold"] != fold or part["held_docs"] != sorted({r["document"] for r in held})
                    or part["held"] != support(held) or part["fit"] != support(fit)):
                raise ValueError("P254 bölüm kimliği farklı")
            scores = part.pop("scores")
            folds.append(part)
            for r,p in zip(held,scores,strict=True):
                if not 0. <= p <= 1.:
                    raise ValueError("P254 geçersiz puan")
                scored.append(dict(fold=fold,score=p,**{k:r[k] for k in
                                   ("id","document","unit","signature","family","gold_key","status")}))
        if len({(r["id"],r["unit"]) for r in scored}) != len(rows) or len(scored) != len(rows):
            raise ValueError("P254 eksik veya yinelenmiş belge dışı puan")
        atomic_json(path,dict(assignment=assignment,folds=folds,rows=scored,summary=support(scored),
                             source=digest(P253/"train.json")))
        store_marker(marker,prep,[path])
    verified(marker,prep,[path.name])
    return read(path)


def passes(score,t):
    return score is not None and t is not None and score >= t


def counts(rows,t):
    return support([r for r in rows if passes(r["score"],t)])


def balanced_rates(rows,t):
    # Each document with a given label has the same mass within that label.
    rates = {}
    for label in ("correct","wrong"):
        group = [r for r in rows if r["status"] == label]
        docs = Counter(r["document"] for r in group)
        hits = Counter(r["document"] for r in group if passes(r["score"],t))
        rates[label] = (math.fsum(hits[d]/n for d,n in docs.items())/len(docs)) if docs else None
    return rates


def choose(rows, shared, floor):
    """Maximize document-averaged TPR minus FPR under the two CALIB support constraints."""
    stats = {}
    for label in ("correct","wrong"):
        group = [r for r in rows if r["status"] == label]
        stats[label] = dict(rows=len(group),docs=len({r["document"] for r in group}),
                            median=median(r["score"] for r in group) if group else None)
    reason = "p253_closed"
    chosen = None
    quality = 0.
    if floor is not None and min(s["docs"] for s in stats.values()) < 2:
        reason = "single_class_or_document"
    elif floor is not None:
        reason = "no_supported_gain"
        docs = Counter((r["status"],r["document"]) for r in rows)
        def weight(r):
            key = r["status"],r["document"]
            sign = 1. if r["status"] == "correct" else -1.
            return sign/(docs[key]*stats[r["status"]]["docs"])
        # Descending complete ties. Prefer a stricter cutoff for equal objective values.
        order = sorted((r for r in rows if r["score"] >= floor),key=lambda r:-r["score"])
        blocks = []
        for score, group in groupby(order,key=lambda r:r["score"]):
            blocks.append((score,math.fsum(weight(r) for r in group)))
        if not blocks or blocks[-1][0] != floor:
            blocks.append((floor,0.))
        gain = 0.
        for t,delta in blocks:
            gain += delta
            if gain <= quality+1e-12:
                continue
            selected = [r for r in shared if passes(r["score"],t)]
            if (any(r["status"] != "correct" for r in selected)
                    or not all(enough(support([r for r in selected if r["split"] == s]))
                               for s in ("fit","threshold"))):
                continue
            chosen, quality, reason = t, gain, "enabled"
    return dict(floor=floor,threshold=chosen,reason=reason,quality=quality,classes=stats,
                before=counts(rows,floor),after=counts(rows,chosen),
                rates_before=balanced_rates(rows,floor),rates_after=balanced_rates(rows,chosen),
                calib_before=counts(shared,floor),calib_after=counts(shared,chosen))


def freeze(out,tick):
    prep = read(out/"run.json")["preparation"]
    marker = out/"fit-receipt.json"
    if not marker.exists():
        oof = crossfit(out,prep,tick)
        old = read(P253/"gate.json")
        shared = shared_rows()
        tick("P254 · Belge dışı puanlar ve 72 ortak CALIB konumuyla eşikler sabitleniyor")
        for r in shared:
            vote = assess(old,r)
            if any(vote[k] != r[k] for k in ("score","threshold","opened")):
                raise ValueError("P253 CALIB puanları değişti")
        groups, limits = {}, {}
        for family in FAMILIES:
            train = [r for r in oof["rows"] if r["family"] == family]
            cal = [r for r in shared if r["family"] == family]
            rule = choose(train,cal,old["thresholds"][family])
            limits[family] = rule["threshold"]
            groups[family] = rule
        validate_limits(old["thresholds"],limits)
        if groups["other_nominal"]["classes"]["wrong"]["rows"] != 272:
            raise ValueError("P254 zarf dışı TRAIN karşılaştırması eksik")
        gate = dict(phase="P254",code=digest(BASE/"model.py"),preparation=prep,layers=old["layers"],
                    features=old["features"],key=old["key"],model=old["model"],thresholds=limits,
                    p253_gate=digest(P253/"gate.json"),crossfit=digest(out/"crossfit.json"),
                    p253_calibration=digest(P253/"calibration.json"),production_selected=False)
        for r in shared:
            r["p254"] = assess(gate,r)
            if r["p254"]["opened"] and (not r["opened"] or r["status"] != "correct"):
                raise ValueError("P254 ortak kanıt kapsamı aşıldı")
        atomic_json(out/"calibration.json",dict(groups=groups,rows=shared,all=support(shared),
                    before=support([r for r in shared if r["opened"]]),
                    after=support([r for r in shared if r["p254"]["opened"]])))
        atomic_json(out/"gate.json",gate)
        store_marker(marker,prep,[out/name for name in FIT_FILES])
    verified(marker,prep,FIT_FILES)
    tick("P254 · A2 sabitlendi. Ek karşılaştırma ve DEV bundan sonra okunacak.")
