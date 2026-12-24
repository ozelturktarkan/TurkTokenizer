"""Frozen input receipts, document separation and restartable batches."""
import gzip
from itertools import combinations, groupby
import json
from functools import lru_cache

from context_p21 import prepare_text, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p198_input_lm.data import DEV_PLAN, TRAIN_PLAN, read, records
from experiments.p198_input_lm.run import verified
from experiments.p251_scoped_pairs import pilot as previous
from stable_p21 import ROOT, digest
from .model import BASE

P251 = previous.BASE / "runs/20261215T034803953856Z"
TRAIN = TRAIN_PLAN.parent / "inner-aligned-units.jsonl.gz"
CALIB = TRAIN_PLAN.parent / "calib-aligned-units.jsonl.gz"
FIT_FILES = ("train.json", "train-receipt.json", "gate.json", "calibration.json")


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P252 girdisi değişti " + name)
    verified(P251 / "receipt.json", digest(previous.BASE / "preparation.json"), previous.OUTPUTS)
    return digest(prep)


def partitions():
    plan = read(DEV_PLAN)
    docs = {"train":set(read(TRAIN_PLAN)["documents"])}
    docs.update({k:set(plan[k+"_documents"]) for k in ("fit","threshold","dev")})
    if (list(map(len, docs.values())) != [271,24,17,36] or plan["sealed_used"]
            or any(a & b for a,b in combinations(docs.values(),2))
            or any(plan["overlap_signatures"].values())):
        raise ValueError("P252 belge planı veya içerik ayrımı geçersiz")
    return docs, plan["context_by_id"]


@lru_cache(maxsize=256)
def context_id(text):
    return signature(prepare_text(text))


def calib_items():
    docs, signatures = partitions()
    items, seen, present = [], set(), set()
    contexts = {"fit":set(), "threshold":set()}
    for sid, group in groupby(records(CALIB), key=lambda r:r["id"]):
        refs = {}
        for r in group:
            if not refs:
                doc, text = r["document"], r["text"]
                split = "fit" if doc in docs["fit"] else "threshold"
                if (sid in seen or doc not in docs[split] or context_id(text) != signatures[sid]):
                    raise ValueError("P252 CALIB kapsamı farklı " + sid)
                seen.add(sid)
                present.add(doc)
                contexts[split].add(signatures[sid])
            if (r["document"] != doc or r["text"] != text or r["unit"] in refs
                    or text[r["start"]:r["end"]] != r["raw"]):
                raise ValueError("P252 CALIB konumu farklı " + sid)
            refs[r["unit"]] = {k:r[k] for k in ("raw","start","end","source_alignment",
                                                  "source_label_resolved","gold_key","reachable")}
        items.append(dict(text=text, id=sid, document=doc, split=split, refs=refs))
    dev = {v for k,v in signatures.items() if k not in seen}
    if (len(items) != 2440 or sum(len(r["refs"]) for r in items) != 27336
            or present != docs["fit"] | docs["threshold"] or contexts["fit"] & contexts["threshold"]
            or dev & (contexts["fit"] | contexts["threshold"])):
        raise ValueError("P252 CALIB ayrımı eksik")
    return items


def batches(out, tick, stage, binding, items, process):
    root = out / stage
    root.mkdir(exist_ok=True)
    prep = read(out / "run.json")["preparation"]
    for start in range(0, len(items), 50):
        chunk = items[start:start+50]
        path = root / f"{start:05d}.json.gz"
        marker = path.with_suffix(".sha.json")
        meta = dict(preparation=prep, binding=binding, start=start, size=len(chunk))
        if marker.exists():
            if read(marker) != dict(meta, sha256=digest(path)):
                raise ValueError("P252 ara kayıt bütünlüğü bozuk " + str(path))
        else:
            temp = path.with_suffix(".tmp")
            with gzip.open(temp, "wt", encoding="utf8", compresslevel=3) as stream:
                for item in chunk:
                    result = process(item)
                    stream.write(json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
            temp.replace(path)
            atomic_json(marker, dict(meta, sha256=digest(path)))
        tick(f"P252 · {stage} · {start+len(chunk)}/{len(items)} kayıt")
        with gzip.open(path, "rt", encoding="utf8") as stream:
            for line, item in zip(stream, chunk, strict=True):
                record = json.loads(line)
                if record["text"] != item["text"] or record.get("id") != item.get("id"):
                    raise ValueError("P252 ara kayıt sırası farklı")
                yield record, line
