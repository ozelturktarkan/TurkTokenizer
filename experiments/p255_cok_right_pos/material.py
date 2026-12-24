"""Read frozen P254 scores and attach only the raw text for the selected locations."""
from collections import Counter, defaultdict
from functools import lru_cache

from context_p21 import signature, source_view
from experiments.p198_input_lm.data import TRAIN, read, records
from experiments.p198_input_lm.run import verified
from experiments.p252_agreement_gate.material import calib_items
from experiments.p254_cok_crossfit import pilot as previous
from experiments.p254_cok_crossfit.material import training_rows
from stable_p21 import ROOT, digest
from .model import ADV, BASE

P254 = previous.BASE/"runs/20261215T053740284876Z"
FIT_FILES = ("train.json","calibration.json","gate.json")


def verify_inputs():
    prep = BASE/"preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P255 girdisi değişti " + name)
    old = digest(previous.BASE/"preparation.json")
    verified(P254/"receipt.json",old,previous.OUTPUTS)
    verified(P254/"fit-receipt.json",old,previous.FIT_FILES)
    verified(P254/"contrast-receipt.json",old,["contrast.json"])
    return digest(prep)


def eligible_train():
    old = read(P254/"gate.json")
    crossfit = read(P254/"crossfit.json")
    source = {(r["id"],r["unit"]):r for r in training_rows()}
    chosen = []
    for r in crossfit["rows"]:
        ref = source.pop((r["id"],r["unit"]))
        if (crossfit["assignment"][r["document"]] != r["fold"]
                or any(r[k] != ref[k] for k in ("document","family","gold_key","status","signature"))):
            raise ValueError("P255 TRAIN eşleşmesi farklı")
        t = old["thresholds"][r["family"]]
        if t is not None and r["score"] >= t:
            chosen.append(dict(r,threshold=t,raw=ref["raw"],start=ref["start"],end=ref["end"],
                               right=ref["right"],token=ref["token"]))
    if source or Counter(r["status"] for r in chosen) != {"correct":628,"wrong":46}:
        raise ValueError("P255 TRAIN kayıtları eksik")
    return chosen


def train_items():
    selected = defaultdict(list)
    for r in eligible_train():
        selected[r["id"]].append(r)
    items = []
    for s in records(TRAIN):
        if s["id"] not in selected:
            continue
        ctx,bounds,_ = source_view(s["tokens"])
        rows = selected.pop(s["id"])
        sig = signature(ctx)
        for r in rows:
            if (sig != r["signature"] or s["document"] != r["document"]
                    or tuple(bounds[r["token"]]) != (r["start"],r["end"],r["unit"])):
                raise ValueError("P255 TRAIN konumu veya bağlamı farklı")
        items.append(dict(id=s["id"],text=ctx.text,rows=rows))
    if selected:
        raise ValueError("P255 eksik TRAIN metni")
    return items


@lru_cache(maxsize=1)
def references():
    return {r["id"]:r for r in calib_items()}


def calibration_items(extra=False):
    src = read(P254/("contrast.json" if extra else "calibration.json"))["rows"]
    by_id = references()
    selected,seen = defaultdict(list),set()
    for row in src:
        sid,i = row["id"],row["unit"]
        item = by_id[sid]
        ref = item["refs"][i]
        if ((sid,i) in seen or row["document"] != item["document"] or row["split"] != item["split"]
                or ref["source_alignment"] != "EXACT_WORD" or not ref["source_label_resolved"]
                or any(row[k] != ref[k] for k in ("start","end","raw","gold_key"))
                or row["status"] != ("correct" if ref["gold_key"] == ADV else "wrong")):
            raise ValueError("P255 CALIB eşleşmesi farklı")
        seen.add((sid,i))
        qualifies = row["p254_pass"] if extra else row["p254"]["opened"]
        if qualifies:
            selected[sid].append({k:row[k] for k in ("id","document","split","unit","raw","start","end",
                                                    "gold_key","status","score","family","right")})
    if (len(seen),sum(map(len,selected.values()))) != ((82,22) if extra else (72,34)):
        raise ValueError("P255 CALIB grupları farklı")
    if extra:
        common = {(r["id"],r["unit"]) for r in read(P254/"calibration.json")["rows"]}
        if seen & common:
            raise ValueError("P255 ortak ve ek CALIB konumları çakışıyor")
    return [dict(id=sid,text=by_id[sid]["text"],rows=rows) for sid,rows in selected.items()]
