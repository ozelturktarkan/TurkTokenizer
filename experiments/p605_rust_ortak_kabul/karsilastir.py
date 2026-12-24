"""Yalnız kapalı Rust çıktısında P571 kararlarını ve P567'nin alternatiflerini karşılaştır."""
from collections import Counter, defaultdict
import csv
import gzip
import json
import math
from itertools import zip_longest

from experiments.p604_rust_uc_kol.karsilastir import STRUCT, position, load_trace, span_map
from .hazirla import (P567, P571, SEAL_567, SEAL_571, ROOT, ARMS, PANELS, require,
                      read, verify, sha, pack)

STAGES = ("P185", "P564", "P565", "P566", "P567", "P568")
GUARD_FILES = {"correct": ("koruma_22021.tsv.gz", 22021), "blocks": ("engellenen_27.tsv", 27),
               "panel": ("panel_515.tsv", 515), "gains": ("kazanim_46.tsv", 46),
               "restored": ("geri_alinan_42.tsv", 42)}
TARGETS = dict(correct=22021, blocks=27, panel=515, gains=46, restored=42, history=489,
               historical_accepted=484, historical_bpe=5)


def table(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def targets(files, source):
    def old(name):
        return verify(P571 / name, files[name])

    prev = {r["address"]: r for r in table(old("kararlar.tsv.gz"))}
    require(len(prev) == 28450, "P571 tekil adresler")
    groups = defaultdict(list)
    for group, (name, expected) in GUARD_FILES.items():
        seen = set()
        for row in table(old(name)):
            addr = row["address"]
            require(row == prev[addr] and addr not in seen, name + " " + addr)
            seen.add(addr)
            groups[addr].append(group)
            if group == "panel" and row["shadow_hit"] == "True" and row["subset"] in ("original", "additional"):
                require(row["shadow"] == row["reference"] and row["expected_ids"], addr)
                groups[addr].append("history")
                if row["subset"] == "additional":
                    require(row["p571_route"] == "BPE", addr)
                    groups[addr].append("historical_bpe")
                else:
                    require(row["p571_state"] == "correct" and row["p571_ids"] == row["expected_ids"], addr)
                    groups[addr].append("historical_accepted")
        require(len(seen) == expected, name)
    require(Counter(g for items in groups.values() for g in items) == TARGETS, "P571 koruma grupları")
    grouped = defaultdict(list)
    ref = ROOT / source["source"]
    receipt = read(verify(ref / "receipt.json", source["receipt_sha256"]))
    for row in table(verify(ref / "kararlar.tsv.gz", receipt["outputs"]["kararlar.tsv.gz"])):
        addr = row["address"]
        oldrow = prev.pop(addr)
        require(all(row[k] == oldrow[k] for k in ("panel", "raw", "reference", "document")), addr)
        grouped[row["panel"], row["sentence"]].append((row, oldrow, groups.get(addr, ())))
    require(not prev, "P571 eksik konum")
    return grouped


def signature(spans):
    return sha([{k: s[k] for k in STRUCT} for s in spans])


def positions(doc, pairs, final, old, counts, guards, diff):
    by_edge = {(s["start"], s["end"]): str(i) for i, s in enumerate(final["spans"])}
    for row, saved, groups in pairs:
        addr = row["address"]
        lo, hi = int(row["start"]), int(row["end"])
        require(doc["text"][lo:hi] == row["raw"] and doc["document"] == row["document"], addr)
        expected = dict(route=saved["p571_route"], state=saved["p571_state"], choice=saved["p571_choice"] or None,
                        ids=json.loads(saved["p571_ids"]), reason=saved["p571_reason"])
        original = position(row, old["spans"])
        require(all(expected[k] == original[k] for k in expected), addr + " P571 arşiv hizası")
        actual = position(row, final["spans"])
        bad = [k for k in expected if expected[k] != actual[k]]
        counts.update(positions=1, same_positions=int(not bad), lost=int(expected["state"] == "correct" and
                      actual["state"] != "correct"), gained=int(expected["state"] != "correct" and actual["state"] == "correct"))
        counts[actual["state"]] += 1
        counts["ref_" + expected["state"]] += 1
        if bad:
            diff("konum", f"{lo}:{hi}", bad, expected, actual)
        index = by_edge.get((lo, hi))
        physical = True
        if "history" in groups:
            paths = final["paths"].get(index, {}).get(saved["shadow"], [])
            physical = json.loads(saved["expected_ids"]) in paths
            if not physical:
                diff("tarihsel aday", f"{lo}:{hi}", ["ids"], json.loads(saved["expected_ids"]), paths)
        for g in groups:
            guards[g] += int(not bad and (physical or g not in ("history", "historical_bpe", "historical_accepted")))


def compare_one(doc, rust, previous, old, alt, pairs, counts, guards, scores, stage_counts, diff):
    sid = doc["sentence"]
    require(all(r["sentence"] == sid and r["text_sha"] == sha(doc["text"])
                for r in (rust, previous, old)), sid + " cümle")
    for arm in ARMS:
        got = rust[arm]["spans"]
        fp = signature(got)
        require(signature(previous[arm]["spans"]) == old["arms"][arm], sid + " P604/P571 kolu " + arm)
        counts["arm_" + arm] += int(fp == old["arms"][arm])
        if fp != old["arms"][arm]:
            diff(arm, "", ["sınır/aday/karar/ID"], old["arms"][arm], fp)
        if rust[arm] != previous[arm]:
            counts["changed_vs_604"] += 1
            diff(arm, "", ["P604 sayısal veya yapısal değişim"], sha(previous[arm]), sha(rust[arm]))
    final = rust["P571"]
    before, after = span_map(old["spans"]), span_map(final["spans"])
    counts.update(sentences=1, spans=len(after), reference_spans=len(before), slots=len(final["stages"]))
    structural = True
    for lo, hi in sorted(before.keys() | after.keys()):
        x, y = before.get((lo, hi)), after.get((lo, hi))
        label = f"{lo}:{hi}"
        bad = ["sınır"] if x is None or y is None else [k for k in STRUCT if x[k] != y[k]]
        if bad:
            counts["span_diffs"] += 1
            counts.update("diff_" + k for k in bad)
            structural = False
            diff("P571", label, bad, x, y)
        if x is None or y is None:
            continue
        for field in ("prob", "risk"):
            a, b = x[field], y[field]
            if a == b:
                continue
            scores["different"] += 1
            if a is None or b is None:
                scores["missing"] += 1
            else:
                delta = abs(a-b)
                require(math.isfinite(delta), sid + " A2")
                scores["max_abs"] = max(scores["max_abs"], delta)
                scores["above_1e_12"] += int(delta > 1e-12)
            diff("A2", label, [field], a, b)
    ids1, ids2 = [[i for s in group.values() for i in s["ids"]] for group in (before, after)]
    require(len(ids1) == old["tokens"] and len(ids2) == final["tokens"], sid + " token sayısı")
    counts.update(tokens=len(ids2), reference_tokens=len(ids1), same_sequences=int(ids1 == ids2),
                  id_diffs=sum(a != b for a, b in zip_longest(ids1, ids2)), same_sentences=int(structural))
    require(old["stages"].keys() == alt.keys(), sid + " P567 birimleri")
    for i in sorted(old["stages"].keys() | final["stages"].keys(), key=int):
        left, right = old["stages"].get(i), final["stages"].get(i)
        if left is None or right is None:
            counts["stage_diffs"] += 1
            diff("aşama", i, ["birim"], left, right)
        elif left != right:
            counts["stage_diffs"] += 1
            first = None
            for j, step in enumerate(STAGES):
                fields = [k for k in ("routes", "reasons") if left[k][j] != right[k][j]]
                if fields:
                    first = first or step
                    stage_counts[step] += 1
            counts["first_" + first] += 1
            diff(first, i, ["aşama"], left, right)
        x, y = alt.get(i), final["p567"].get(i)
        if x and x["alt"]:
            counts["reference_alts"] += 1
        if y and y["alt"]:
            counts["alternatives"] += 1
        if x != y:
            counts["alternative_diffs"] += 1
            diff("P567", i, ["rakip/kimlik/ret"], x, y)
    positions(doc, pairs, final, old, counts, guards, diff)


def compare(out, batches, traces, prev, prior, source, tick):
    ref = read(verify(P571 / "receipt.json", SEAL_571))
    saved = read(verify(prev / "motor.json", prior["outputs"]["motor.json"]))
    require(ref["models"] == saved["models"] and ref["a1_contract_id"] == saved["a1"], "P571 model bağı")
    files = ref["outputs"]
    index = read(verify(P571 / "iz_makbuzu.json", files["iz_makbuzu.json"]))
    prior_files = read(verify(prev / "iz_makbuzu.json", prior["outputs"]["iz_makbuzu.json"]))["files"]
    require(index["batches"].keys() == batches.keys() == prior_files.keys() == traces.keys(), "51 parti")
    alt_ref = read(verify(P567 / "receipt.json", SEAL_567))
    path = verify(P567 / "izler.jsonl.gz", alt_ref["outputs"]["izler.jsonl.gz"])
    grouped = targets(files, source)
    guards = Counter(dict.fromkeys(TARGETS, 0))
    scores = Counter(different=0, missing=0, max_abs=0., above_1e_12=0)
    stage_counts = Counter(dict.fromkeys(STAGES, 0))
    by_panel = {panel: Counter(dict.fromkeys(
        "span_diffs id_diffs stage_diffs alternative_diffs changed_vs_604 same_positions same_sequences "
        "correct wrong unknown bpe split arm_P185 arm_A arm_B alternatives reference_alts".split(), 0))
        for panel in PANELS}
    with gzip.open(path, "rt", encoding="utf8") as records, gzip.open(
            out / "farklar.tsv.gz", "wt", encoding="utf-8-sig", newline="") as dst:
        writer = csv.writer(dst, delimiter="\t", lineterminator="\n")
        writer.writerow(["panel", "cümle", "aşama", "aralık veya birim", "alan", "referans", "Rust"])

        def diff(layer, index, fields, a, b):
            writer.writerow([panel, doc["sentence"], layer, index, ",".join(fields),
                             pack(a).decode(), pack(b).decode()])

        for number, (name, docs) in enumerate(batches.items(), 1):
            panel = name.split("_")[0]
            marker = read(verify(P571 / "partiler" / (name + ".sha.json"), index["batches"][name]))
            require(marker == dict(phase="P571", preparation=ref["preparation"], panel=panel, batch=name,
                                   n=len(docs), inputs=sha(docs), sha256=marker["sha256"]), name + " P571")
            archive = load_trace(P571 / "partiler" / (name + ".json.gz"), marker["sha256"])
            previous = load_trace(prev / "izler" / (name + ".json.gz"), prior_files[name])
            current = load_trace(out / "izler" / (name + ".json.gz"), traces[name])
            for doc, rust, past, old in zip(docs, current, previous, archive, strict=True):
                alt = json.loads(next(records))
                require((alt["panel"], alt["sentence"]) == (panel, doc["sentence"]), name + " P567 izi")
                pairs = grouped.pop((panel, doc["sentence"]), [])
                compare_one(doc, rust, past, old, alt["trace"], pairs, by_panel[panel], guards, scores,
                            stage_counts, diff)
            if number % 10 == 0 or number == len(batches):
                tick(f"P571 ve P567 · {number}/51 parti · {guards['correct']} doğru korundu")
        require(not grouped and next(records, None) is None, "P567 ve P571 kapsamı")
    total = Counter()
    for panel, c in by_panel.items():
        require((c["sentences"], c["positions"]) == PANELS[panel], panel + " konum ve cümle kapsamı")
        total.update(c)
    require((total["reference_spans"], total["reference_tokens"]) == (65129, 99685)
            and [total["ref_" + k] for k in ("correct", "wrong", "unknown", "bpe", "split")]
            == [22021, 388, 1297, 4634, 110], "P571 referans toplamları")
    decisions = total["same_positions"] == 28450 and total["same_sequences"] == 2497 and not total["span_diffs"]
    stages = not total["stage_diffs"] and not total["alternative_diffs"] and total["slots"] == 28065
    arms = all(total["arm_" + a] == 2497 for a in ARMS)
    structural = decisions and stages and arms and guards == TARGETS
    return dict(totals=total, by_panel=by_panel, guards=guards, expected=TARGETS, final_match=decisions,
                stage_match=stages, stage_differences=stage_counts, structural_match=structural,
                same_as_p604=not total["changed_vs_604"], scores=scores,
                scores_close=not (scores["missing"] or scores["above_1e_12"]),
                exact=structural and not (scores["different"] or total["changed_vs_604"]))
