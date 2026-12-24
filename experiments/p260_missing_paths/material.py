"""Pinned P259 positions, original TRAIN supervision and the P21 cache overlay."""
from collections import Counter, defaultdict
from pathlib import Path
import json

from stable_p21 import ROOT, digest
from experiments.p259_unseen_forms.material import NATURAL, PLAN, form, read, records
from morphology_p21 import source_path

BASE = Path(__file__).resolve().parent
PREV = BASE.parent / "p259_unseen_forms"
RUN = PREV / "runs/20261215T091030921930Z"
P11 = ROOT / "results_architecture_p11"
P21 = ROOT / "results_architecture_p21"
PARENT = P11 / "typed-cache-manifest.json"
DELTA = P21 / "candidate-delta-manifest.json"
CACHES = (P11 / "typed-native-candidates.jsonl.gz", P11 / "native-trained/typed-train-candidates.jsonl.gz",
          P21 / "candidate-delta.jsonl.gz")
LOCK = ROOT / "releases/p21-stable/lock.json"


def rel(p):
    return p.relative_to(ROOT).as_posix()


def require(ok, message):
    if not ok:
        raise ValueError("P260 · " + message)


def verify_inputs():
    prep = BASE / "preparation.json"
    pins = read(prep)["inputs"]
    for name, expected in pins.items():
        require(digest(ROOT / name) == expected, "Girdi değişti " + name)
    lock = read(LOCK)
    review = read(PREV / "inceleme-makbuzu.json")
    require(review["archive"] == RUN.name and not review["sealed_test_used"]
            and review["status"] == "REVIEW_COMPLETE", "P259 inceleme sürümü farklı")
    for path in (PREV / "preparation.json", RUN / "receipt.json", RUN / "archive-receipt.json",
                 RUN / "archive.json", RUN / "units.jsonl.gz", RUN / "result.json", PREV / "inceleme.json"):
        table = "output_sha256" if path.name == "inceleme.json" else "source_sha256"
        require(pins[rel(path)] == review[table][rel(path)], "P259 inceleme kaydı farklı " + path.name)
    for name, outputs in (("receipt.json", ("archive-receipt.json","archive.json","result.json","units.jsonl.gz")),
                          ("archive-receipt.json", ("archive.json","units.jsonl.gz"))):
        marker = read(RUN / name)
        require(marker["preparation"] == pins[rel(PREV / "preparation.json")] and
                all(marker["outputs"][n] == pins[rel(RUN / n)] for n in outputs), "P259 makbuzu farklı " + name)
    require(read(RUN / "archive.json")["a1"] == lock["a1_contract_id"], "A1 sözleşmesi farklı")
    for path in (NATURAL, PLAN):
        receipt = read(path.parent / "release-receipt.json")
        require(not receipt["sealed_used"] and receipt["artifact_sha256"][path.name] == pins[rel(path)]
                == read(PREV / "preparation.json")["inputs"][rel(path)], "Kaynak farklı " + path.name)
    parent, delta = read(PARENT), read(DELTA)
    require(not parent["sealed_used"] and parent["all_candidates_replayed"] and not delta["heldout_labels_read"]
            and delta["parent_manifest_sha256"] == pins[rel(PARENT)] and delta["sha256"] == pins[rel(CACHES[-1])],
            "P11 ve P21 arşiv zinciri farklı")
    for p in CACHES[:2]:
        key = p.relative_to(P11).as_posix().replace("/", chr(92))
        require(parent["files"][key]["typed_sha256"] == pins[rel(p)], "P11 arşivi farklı " + key)
    for manifest in (parent, delta):
        for name, expected in manifest["source_sha256"].items():
            require(digest(ROOT / name) == expected, "Arşiv kaynağı değişti " + name)
    return digest(prep)


def subset():
    items = read(PREV / "inceleme.json")["absent_rows"]
    require(len(items) == len({(r["id"],r["unit"]) for r in items}) == 767
            and len({r["form"] for r in items}) == 582 and len({r["raw"] for r in items}) == 601
            and len({r["document"] for r in items}) == 51
            and Counter(r["diagnostic"] for r in items) == dict(empty=392, different_root=188,
                    same_root_different_pos=162, same_root_and_pos=25), "P259 hedefleri farklı")
    return items


def relation(gold, keys):
    if not keys:
        return "empty"
    root, pos = json.loads(gold)[:2]
    matches = [json.loads(k)[1] for k in keys if json.loads(k)[0] == root]
    return ("different_root" if not matches else
            "same_root_and_pos" if pos in matches else "same_root_different_pos")


def positions():
    wanted = {(r["id"],r["unit"]):r for r in subset()}
    held = read(PLAN)["roles"]
    rows = []
    for r in records(RUN / "units.jsonl.gz"):
        if r["source_alignment"] != "EXACT_WORD" or not r["eligible"] or r["seen"] or r["reachable"]:
            continue
        loc = r["id"],r["unit"]
        prior = wanted.pop(loc, None)
        require(prior and all(r[k] == v for k,v in prior.items() if k != "diagnostic")
                and r["outcome"] == "absent" and r["search_complete"] and r["boundary_allowed"]
                and held[r["document"]] == r["role"] and r["text"][r["start"]:r["end"]] == r["raw"]
                and form(r["raw"]) == r["form"] and json.loads(r["gold_key"])[:2] == [r["root"],r["root_pos"]],
                f"P259 konum eşleşmedi {loc}")
        selected = r["selected_key"]
        require(prior["diagnostic"] == relation(r["gold_key"], [selected] if selected else []),
                f"P259 seçili yol farklı {loc}")
        r["diagnostic"] = prior["diagnostic"]
        rows.append(r)
    require(not wanted and len(rows) == 767, "P259 konumu eksik")
    return rows


def attach_source(rows):
    lookup = defaultdict(list)
    for r in rows:
        lookup[r["id"]].append(r)
    for s in records(NATURAL):
        for r in lookup.pop(s["id"], []):
            t = s["tokens"][r["token"]]
            require(r["document"] == s["document"] and t["raw"] == r["raw"] and
                    source_path(t["gold"])["key"] == r["gold_key"], "P15 kaynak yolu farklı " + r["id"])
            alternatives = []
            for label in t.get("candidates") or []:
                path = source_path(label) if isinstance(label, str) else None
                if path and path["key"] != r["gold_key"]:
                    alternatives.append(dict(label=label, key=path["key"]))
            r["source"] = dict(gold=t["gold"], line=t["source_line"], original=t.get("original_gold"),
                               quality=t.get("quality_status"), alternatives=alternatives)
    require(not lookup, "P15 kaynak konumu eksik")


def inventory(raws, analyzer, tick):
    # The same order and exact surface keys as architecture_p17.joint.load_cache
    # and architecture_p21.data.load_provider. Never use a normalized cache key.
    from grammar_p21 import affected
    cache, origins = {}, {}
    for name, path in zip(("P11","P11_TRAIN","P21_DELTA"), CACHES):
        if name == "P21_DELTA":
            for raw in list(cache):
                if affected(raw):
                    del cache[raw], origins[raw]
        tick("P260 · Aday arşivi " + name)
        for row in records(path):
            raw = row["raw"]
            if raw in raws:
                cache[raw], origins[raw] = row, name
    missing = sorted(raws - set(cache))
    if missing:
        tick(f"P260 · Yalnız arşivde bulunmayan {len(missing)} yazılış için kilitli A1")
        for raw in missing:
            cache[raw], origins[raw] = analyzer.candidates(raw), "P21_LIVE"
    return cache, origins
