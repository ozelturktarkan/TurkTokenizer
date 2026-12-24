"""Yalnız kapanmış Rust izlerini P563 ile eşleştir. Model veya aday üreticisi yüklenmez."""
import csv
import gzip
import json
import math
from collections import Counter, defaultdict
from itertools import zip_longest

from .hazirla import ARMS, PANELS, digest, read, require, sha, verify

EPS = 1e-12
STRUCT = ("start", "end", "kind", "keys", "complete", "boundary", "physical_order",
          "chosen", "chosen_ids", "reason", "route", "ids")
STATES = ("correct", "wrong", "unknown", "bpe", "split")


def load_trace(path, checksum):
    with gzip.open(verify(path, checksum), "rb") as source:
        return json.load(source)


def span_map(spans):
    result = {(s["start"], s["end"]): s for s in spans}
    require(len(result) == len(spans) and list(result) == sorted(result), "Birim sırası")
    return result


def position(row, spans):
    """P563 DEV bölünmesini P225'in kısmi kabulünden ayrı tut."""
    lo, hi = int(row["start"]), int(row["end"])
    pieces = [s for s in spans if s["start"] < hi and s["end"] > lo]
    require(pieces, row["address"])
    one = len(pieces) == 1 and (pieces[0]["start"], pieces[0]["end"]) == (lo, hi)
    selected = pieces[0] if one else {}
    ids = [n for s in pieces for n in s["ids"]]
    if one:
        route = selected["route"]
    elif row["panel"] == "DEV":
        route = "SPLIT"
    else:
        route = "PARTIAL" if any(s["route"] == "MORPH" for s in pieces) else "BPE"
    if route in ("BPE", "SPLIT"):
        state = route.lower()
    elif row["known"] != "True":
        state = "unknown"
    elif (route == "MORPH" and selected["chosen"] == row["reference"] and
          (row["panel"] == "DEV" or ids == json.loads(row["full_ids"]))):
        state = "correct"
    else:
        state = "wrong"
    return dict(route=route, state=state, choice=selected.get("chosen"), ids=ids,
                reason=selected.get("reason", "MULTI_SPAN"), chosen_ids=selected.get("chosen_ids"))


def compare_sentence(doc, arm, ref, actual, rows, stats, write):
    sid = doc["sentence"]
    require(ref["sentence"] == sid and ref["text_sha"] == sha(doc["text"]), sid + " P563 sıra")
    old = span_map(ref["spans"])
    new = span_map(actual["spans"])
    gold_ids = [i for s in old.values() for i in s["ids"]]
    got_ids = [i for s in new.values() for i in s["ids"]]
    require(len(gold_ids) == ref["tokens"] and len(got_ids) == actual["tokens"], sid + " ID sayısı")
    stats.update(sentences=1, reference_tokens=len(gold_ids), tokens=len(got_ids),
                 token_sentences=int(gold_ids == got_ids), spans=len(new), reference_spans=len(old),
                 token_diffs=sum(x != y for x, y in zip_longest(gold_ids, got_ids)))
    exact = True
    structural = True
    for lo, hi in sorted(old.keys() | new.keys()):
        left, right = old.get((lo, hi)), new.get((lo, hi))
        if left is None or right is None:
            diff = ["span"]
            numeric = []
        else:
            diff = [k for k in STRUCT if left[k] != right[k]]
            numeric = []
            for k in ("prob", "risk"):
                a, b = left[k], right[k]
                if a is None and b is None:
                    continue
                stats[k + "_n"] += 1
                if a == b:
                    continue
                stats[k + "_diff"] += 1
                if a is None or b is None:
                    stats[k + "_missing"] += 1
                    numeric.append(k + "_missing")
                else:
                    delta = abs(a - b)
                    require(math.isfinite(delta), sid + " puan")
                    stats[k + "_max"] = max(stats[k + "_max"], delta)
                    stats[k + "_over"] += int(delta > EPS)
                    numeric.append(k)
        if diff:
            stats["struct_diff"] += 1
            stats.update("diff_" + k for k in diff)
            structural = False
        if diff or numeric:
            exact = False
            write(arm, sid, lo, hi, "birim", diff + numeric, left, right)
    stats.update(exact_sentences=int(exact), structural_sentences=int(structural))
    for row in rows:
        lo, hi = int(row["start"]), int(row["end"])
        require(row["raw"] == doc["text"][lo:hi] and row["document"] == doc["document"], row["address"])
        a = position(row, ref["spans"])
        b = position(row, actual["spans"])
        for k, val in a.items():
            archived = row[arm + "_" + k]
            if k in ("ids", "chosen_ids"):
                archived = json.loads(archived) if archived else None
            require((archived or None) == (val or None), f"{row['address']} · {arm} · P563 {k}")
        stats.update(positions=1)
        stats["ref_" + a["state"]] += 1
        stats[b["state"]] += 1
        stats["lost"] += int(a["state"] == "correct" and b["state"] != "correct")
        stats["gained"] += int(a["state"] != "correct" and b["state"] == "correct")
        diff = [k for k in a if a[k] != b[k]]
        if diff:
            stats["position_diff"] += 1
            write(arm, sid, lo, hi, "konum", diff, a, b)


def compare(out, folder, receipt, batches, traces, tick):
    def verified(name):
        return verify(folder / name, receipt["outputs"][name])

    summary = read(verified("sonuclar.json"))["evaluation"]
    index = read(verified("tarama_makbuzu.json"))
    require(index["models"] == receipt["models"] and index["preparation"] == receipt["preparation"]
            and set(index["batches"]) == {f"{a}/{k}" for a in ARMS for k in batches}, "P563 153 parti")
    targets = defaultdict(list)
    addresses = set()
    with gzip.open(verified("kararlar.tsv.gz"), "rt", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            require(r["address"] not in addresses, r["address"])
            addresses.add(r["address"])
            targets[r["panel"], r["sentence"]].append(r)
    require(len(addresses) == summary["positions"] == 28450, "P563 konum sayısı")
    metrics = ["sentences", "tokens", "reference_tokens", "spans", "reference_spans", "token_sentences",
               "token_diffs", "positions", "position_diff", "lost", "gained", "struct_diff", "exact_sentences",
               "structural_sentences", *STATES, *("ref_" + s for s in STATES)]
    metrics += ["diff_" + k for k in (*STRUCT, "span")]
    metrics += [f"{k}_{name}" for k in ("prob", "risk") for name in ("n", "max", "over", "missing", "diff")]
    stats = {panel: {a: Counter(dict.fromkeys(metrics, 0)) for a in ARMS} for panel in PANELS}
    with gzip.open(out / "farklar.tsv.gz", "wt", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["kol", "panel", "cümle", "baş", "son", "katman", "alanlar", "P563", "Rust"])

        def write(arm, sid, lo, hi, level, diff, left, right):
            def dump(v):
                return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
            writer.writerow([arm, panel, sid, lo, hi, level, ",".join(diff), dump(left), dump(right)])

        for num, (name, docs) in enumerate(batches.items(), 1):
            panel = name.split("_")[0]
            actual = load_trace(out / "izler" / (name + ".json.gz"), traces[name])
            for a in ARMS:
                key = a + "/" + name
                marker = read(verify(folder / (key + ".sha.json"), index["batches"][key]))
                require(marker["arm"] == a and marker["batch"] == name and marker["n"] == len(docs)
                        and marker["source"] == sha(docs) and marker["preparation"] == receipt["preparation"], key)
                ref = load_trace(folder / (key + ".json.gz"), marker["sha256"])
                for doc, old, new in zip(docs, ref, actual, strict=True):
                    require(new["text_sha"] == sha(doc["text"]) and new["sentence"] == doc["sentence"], name)
                    compare_sentence(doc, a, old, new[a], targets.get((panel, doc["sentence"]), []),
                                     stats[panel][a], write)
            if num % 10 == 0 or num == len(batches):
                tick(f"P563 karşılaştırması · {num}/{len(batches)} parti · üç kol")
    totals = {}
    for a in ARMS:
        t = Counter()
        for panel, (sentences, positions) in PANELS.items():
            c = stats[panel][a]
            original = summary["reports"][panel + "_full"]["totals"][a]
            require(c["sentences"] == sentences and c["positions"] == positions
                    and c["reference_tokens"] == summary["performance"][panel][a]["tokens"]
                    and all(c["ref_" + k] == original[k] for k in STATES), panel + " " + a + " P563 toplamları")
            for k, v in c.items():
                if k.endswith("_max"):
                    t[k] = max(t[k], v)
                else:
                    t[k] += v
        t["structural_match"] = not (t["position_diff"] or t["struct_diff"] or t["token_diffs"])
        t["scores_close"] = not any(t[k + x] for k in ("risk", "prob") for x in ("_missing", "_over"))
        t["exact"] = t["structural_match"] and t["exact_sentences"] == t["sentences"]
        totals[a] = t
    return dict(arms=totals, panels=stats, tolerance=EPS,
                exact=all(t["exact"] for t in totals.values()),
                structural_match=all(t["structural_match"] for t in totals.values()),
                scores_close=all(t["scores_close"] for t in totals.values()))
