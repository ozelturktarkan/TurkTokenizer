"""Re-use the frozen P252 opportunity set, never its fitted A2 score."""
from collections import Counter

from context_p21 import prepare_text, signature, source_view
from experiments.p198_input_lm.data import TRAIN, read, records
from experiments.p198_input_lm.run import verified
from experiments.p252_agreement_gate import pilot as previous
from experiments.p252_agreement_gate.material import calib_items, partitions
from morphology_p21 import source_path
from path_ranker_p21 import lower
from stable_p21 import ROOT, digest
from .model import ADV, BASE, target

P252 = previous.BASE / "runs/20261215T041314634584Z"
FIT_FILES = ("train.json","train-receipt.json","gate.json","calibration.json")


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P253 girdisi değişti " + name)
    train_receipt = read(TRAIN.parent / "release-receipt.json")
    if train_receipt["artifact_sha256"][TRAIN.name] != digest(TRAIN):
        raise ValueError("P253 TRAIN kaynağı P15 makbuzuyla uyuşmuyor")
    old = digest(previous.BASE / "preparation.json")
    verified(P252 / "receipt.json",old,previous.OUTPUTS)
    verified(P252 / "fit-receipt.json",old,previous.FIT_FILES)
    return digest(prep)


def training(context):
    docs, signatures = partitions()
    external = set(signatures.values())
    rows, skipped, seen = [], Counter(), set()
    for s in records(TRAIN):
        if s["document"] not in docs["train"]:
            raise ValueError("P253 TRAIN belge ayrımı bozuk")
        tokens = s["tokens"]
        indices = [i for i,t in enumerate(tokens) if lower(t["raw"]) == "çok"]
        if not indices:
            continue
        ctx, bounds, by_unit = source_view(tokens)
        sig = signature(ctx)
        if sig in external:
            skipped["overlap"] += len(indices)
            continue
        for i in indices:
            t = tokens[i]
            start,end,j = bounds[i]
            if by_unit.get(j) != i:
                skipped["unaligned"] += 1
                continue
            path = source_path(t["gold"]) if t["gold"] else None
            if not path:
                skipped["unresolved"] += 1
                continue
            key = (s["id"],i)
            if key in seen:
                raise ValueError("P253 yinelenen TRAIN konumu")
            seen.add(key)
            rows.append(dict(id=s["id"], document=s["document"], unit=j, token=i, raw=t["raw"],
                             start=start, end=end, signature=sig, gold_key=path["key"],
                             status="correct" if path["key"] == ADV else "wrong", **context.observe(ctx,j)))
    return rows, skipped


def archived():
    # Text, alignment and labels come from the P21 reference, not old A2 predictions.
    items = {item["id"]:item for item in calib_items()}
    seen, positions = set(), []
    for old in read(P252 / "calibration.json")["rows"]:
        if not target(old["raw"],old["key"]):
            continue
        sid, i = old["id"], old["unit"]
        item = items[sid]
        ref = item["refs"][i]
        if (old["split"] != item["split"] or old["document"] != item["document"]
                or any(old[k] != ref[k] for k in ("raw","start","end","gold_key"))
                or (sid,i) in seen):
            raise ValueError("P253 CALIB arşivi farklı " + sid)
        seen.add((sid,i))
        status = "unknown"
        if ref["source_alignment"] == "EXACT_WORD" and ref["source_label_resolved"] and ref["gold_key"]:
            status = "correct" if ref["gold_key"] == ADV else "wrong"
        if status != old["status"]:
            raise ValueError("P253 CALIB etiketi farklı")
        positions.append(dict(id=sid, unit=i, split=item["split"], document=item["document"],
                              text=item["text"], raw=ref["raw"], start=ref["start"], end=ref["end"],
                              gold_key=ref["gold_key"], status=status, ids=old["ids"]))
    if Counter(r["split"] for r in positions) != {"fit":33,"threshold":39}:
        raise ValueError("P253 CALIB hedefleri eksik")
    return positions


def calibration(context):
    rows = archived()
    for r in rows:
        ctx = prepare_text(r.pop("text"))
        r.update(signature=signature(ctx), **context.observe(ctx,r["unit"]))
    return rows
