import json
from collections import Counter
from pathlib import Path

from stable_p21 import ROOT, digest
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals import pilot as p208
from experiments.p208_context_signals.lexicon import unmark
from experiments.p209_person_witness import pilot as p209
from experiments.p210_person_paths.pilot import physical
from experiments.p211_calendar_day import pilot as p211
from .evidence import collect, evidence_for, query

BASE = Path(__file__).resolve().parent
ARCHIVE = p211.BASE / "runs/20261206T175532982013Z"
OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")
# Held out of inference. These positions label the prespecified evaluation questions.
TARGETS = {("3.109.35", 6): "Garanti Bankası’na", ("3.154.12", 2): "Merkez Bankası’na",
           ("3.263.21", 12): "Ziraat Bankası’na", ("3.17.2", 20): "Rüzgarlı Sokak’ta",
           ("3.199.2", 3): "Sofyalı Sokak’ta"}
NEGATIVE = ("3.113.86", 6)


def verify():
    prep = BASE / "preparation.json"
    for name, expected in p208.read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P212 girdisi değişti " + name)
    verified(ARCHIVE / "receipt.json", p211.verify(), p211.OUTPUTS)
    return digest(prep)


def decide(before, request, doc, bank, overlap):
    empty = {"proper": [], "common": []}
    if before[0] != "abstain" or request is None:
        return before, "kapsam dışında", empty, {}
    pair, key = request
    votes, excluded = evidence_for(pair, doc, bank, overlap)
    if votes["common"]:
        return before, "cins isim tanığı var", votes, excluded
    if votes["proper"]:
        return ["PROPN", [key]], "ayrı belgede tam ad", votes, excluded
    return before, "uygun tam ad tanığı yok", votes, excluded


def measure(rows, pools, requests, bank, overlap, stream):
    counts = Counter()
    totals = {"P211": Counter(), "P212": Counter()}
    focus = []
    for row, request in zip(rows, requests, strict=True):
        before = row["calendar"]
        after, reason, votes, excluded = decide(before, request, row["document"], bank, overlap)
        gold = row["reference"]
        tag = json.loads(gold)[1]
        pool = pools[row["word"]]["inventory"]
        old = physical(before[1], gold, pool)
        new = physical(after[1], gold, pool)
        if old != row["correct_physical"]:
            raise ValueError("P211 fiziksel ID denetimi uyuşmuyor")
        for arm, decision in (("P211", before), ("P212", after)):
            p208.tally(totals[arm], gold, dict(stance=decision[0], keys=decision[1]), pool)
        at = row["sentence"], row["token"]
        changed = after != before
        counts["rows"] += 1
        counts["prior_single_preserved"] += int(old and new and not changed)
        counts["false_proper"] += int(changed and tag == "NOUN" and after[0] == "PROPN")
        counts["common_preserved"] += int(tag == "NOUN" and not changed)
        counts["wrong_changed"] += int(changed and not new)
        if at in TARGETS:
            counts["targets"] += 1
            counts["targets_gained"] += int(changed and new)
        else:
            counts["controls"] += 1
            counts["controls_preserved"] += int(not changed)
        if at == NEGATIVE:
            counts["negative_abstains"] += int(before == after and after[0] == "abstain" and tag == "NOUN")
        detail = dict(sentence=row["sentence"], document=row["document"], token=row["token"], word=row["word"],
                      text=row["text"], start=row["start"], end=row["end"], previous=before, current=after,
                      pair=request[0] if request else None, reference=gold, reason=reason, evidence=votes,
                      excluded=excluded, physical_correct=new,
                      proper_ids={k: pool["proper"][k] for k in after[1] if k in pool["proper"]})
        stream.write(json.dumps(detail, ensure_ascii=False) + "\n")
        if at in TARGETS or at == NEGATIVE:
            docs = sorted({w["corpus"] + "/" + w["document"] for w in votes["proper"]})
            focus.append(dict(name=TARGETS.get(at, "sperm bankasına"), sentence=at[0], stance=after[0],
                              reason=reason, documents=docs, excluded=excluded,
                              physical=detail["proper_ids"], positive=at in TARGETS))
    return dict(counts=counts, totals=totals, focus=focus)


def execute(out, tick):
    with (ARCHIVE / "decisions.jsonl").open(encoding="utf8") as src:
        rows = list(map(json.loads, src))
    pools = p208.read(p209.ARCHIVE / "by-form.json")
    positions = {(r["sentence"], r["token"]) for r in rows}
    if (len(positions) != len(rows) or len(rows) != 313 or not (set(TARGETS) | {NEGATIVE}) <= positions
            or len({r["document"] for r in rows}) != 92
            or any(unmark(r["text"][r["start"]:r["end"]]) != r["word"] for r in rows)):
        raise ValueError("P211 panel üyeliği veya hedef konumları uyuşmuyor")
    requests = [query(r["text"][:r["start"]], pools[r["word"]]["inventory"]) for r in rows]
    wanted = {q[0] for r, q in zip(rows, requests) if q and r["calendar"][0] == "abstain"}
    tick("Hedef belge ve yinelenen cümle denetimi")
    bank, overlap = collect(rows, wanted, p208.read(p209.PLAN), tick)
    tick("313 konum, beş hedef ve 208 cins isimde fiziksel yollar")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        result = measure(rows, pools, requests, bank, overlap, stream)
    counts = result["counts"]
    parent = p208.read(ARCHIVE / "result.json")
    if result["totals"]["P211"] != parent["totals"]["calendar"]:
        raise ValueError("P211 başlangıç sayımları uyuşmuyor")
    safe = (counts["wrong_changed"] == counts["false_proper"] == 0 and counts["negative_abstains"] == 1
            and counts["common_preserved"] == 208 and counts["prior_single_preserved"] == 11
            and counts["controls_preserved"] == counts["controls"] == 308)
    return dict(**result, controls_passed=safe, success=safe and counts["targets_gained"] > 0,
                all_five=counts["targets_gained"] == counts["targets"] == 5, baseline=parent["baseline"],
                p211_run=ARCHIVE.name)
