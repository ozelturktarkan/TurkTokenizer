from collections import Counter
import json
from pathlib import Path

from stable_p21 import ROOT, digest
from experiments.p180_bulk_admission.run import records
from experiments.p181_path_support.support import TRAIN
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals import pilot as p208
from experiments.p208_context_signals.signals import view
from experiments.p209_person_witness import pilot as p209
from experiments.p210_person_paths.pilot import physical
from experiments.p210_person_paths.rules import Morphology
from experiments.p213_person_action import pilot as p213
from .transfer import collect, project

BASE = Path(__file__).resolve().parent
ARCHIVE = p213.BASE / "runs/20261206T184551115588Z"
OUTPUTS = p213.OUTPUTS
NEGATIVE = ("3.65.11", 8)


def verify():
    prep = BASE / "preparation.json"
    for name, expected in p208.read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P214 girdisi değişti " + name)
    verified(ARCHIVE / "receipt.json", p213.verify(), p213.OUTPUTS)
    return digest(prep)


def panel():
    with (ARCHIVE / "decisions.jsonl").open(encoding="utf8") as stream:
        rows = list(map(json.loads, stream))
    positions = {(r["sentence"], r["token"]) for r in rows}
    if (len(rows) != 313 or len(positions) != len(rows) or len({r["document"] for r in rows}) != 92
            or len({r["word"] for r in rows}) != 56 or not (set(p213.CONTROLS) | {p213.POSITIVE}) <= positions):
        raise ValueError("P213 paneli uyuşmuyor")
    return rows


def measure(rows, pools, source, morph, stream):
    totals = {arm: Counter() for arm in ("P213", "window_transfer", "P214")}
    counts = Counter()
    focus, changes = [], []
    for row in rows:
        left, right = view(row["text"], row["start"], row["end"], row["word"])
        pool = pools[row["word"]]["inventory"]
        previous = row["current"]
        window, current, clue = project(row, left, right, pool, source["mentions"], morph)
        # The target position judgments and gold are used only after the decision.
        at = row["sentence"], row["token"]
        gold = row["reference"]
        tag = json.loads(gold)[1]
        for name, (stance, keys) in (("P213", previous), ("window_transfer", window), ("P214", current)):
            p208.tally(totals[name], gold, dict(stance=stance, keys=keys), pool)
        ids = {k: pool["proper"][k] for k in current[1] if k in pool["proper"]}
        old_ids = {k: pool["proper"][k] for k in previous[1] if k in pool["proper"]}
        old_correct = physical(previous[1], gold, pool)
        if old_ids != row["proper_ids"] or old_correct != row["physical_correct"]:
            raise ValueError("P213 fiziksel ID doğrulaması başarısız")
        correct = physical(current[1], gold, pool)
        same = current == previous and old_ids == ids
        counts["rows"] += 1
        counts["using_transfer"] += int(bool(clue["witnesses"]))
        counts["previous_physical_preserved"] += int(old_correct and same and correct)
        counts["active"] += int(previous[0] != "abstain")
        counts["active_preserved"] += int(previous[0] != "abstain" and same)
        counts["common_preserved"] += int(tag == "NOUN" and same)
        counts["false_proper"] += int(tag == "NOUN" and not same and current[0] == "PROPN")
        counts["wrong_change"] += int(not same and not correct)
        counts["gains"] += int(not same and correct)
        if at == p213.POSITIVE:
            counts["positive"] += int(previous[0] == "abstain" and correct and bool(clue["witnesses"])
                                      and clue["link"] == "genitive_relative" and clue["verb"] == "çalıştırdığı")
        else:
            counts["other_preserved"] += int(same)
        if at == NEGATIVE:
            counts["negative"] += int(same and current[0] == "abstain" and bool(clue["witnesses"])
                                      and clue["link"] is None and clue["nearby"] == "oynadık")
        if at in p213.CONTROLS:
            counts["role_controls_preserved"] += int(same and current[0] == "abstain" and clue["link"] is None)
        detail = dict(document=row["document"], sentence=at[0], token=at[1], word=row["word"], text=row["text"],
                      start=row["start"], end=row["end"], reference=gold, previous=previous, window=window,
                      current=current, evidence=clue, proper_ids=ids, physical_correct=correct)
        stream.write(json.dumps(detail, ensure_ascii=False) + "\n")
        if at in p213.CONTROLS or at == p213.POSITIVE:
            focus.append(dict(name=p213.CONTROLS.get(at, "Şenol Güneş’in çalıştırdığı Trabzonspor"), **detail))
        if not same:
            changes.append(dict(sentence=at[0], token=at[1], correct=correct, keys=current[1], ids=ids))
    return dict(totals=totals, counts=counts, focus=focus, changes=changes)


def execute(out, tick):
    rows = panel()
    donor = p208.read(BASE / "preparation.json")["witness"]
    tick("Kayıtlı iki TRAIN tanığı, unvan ve belge örtüşmesi")
    source = collect(records(TRAIN), {r["document"] for r in rows}, p208.read(p209.PLAN),
                     donor["document"], donor["locations"])
    tick("313 konumda ön ad aktarımı, P213 eylem bağı ve fiziksel ID denetimi")
    pools = p208.read(p209.ARCHIVE / "by-form.json")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        result = measure(rows, pools, source, Morphology(), stream)
    parent = p208.read(ARCHIVE / "result.json")
    if result["totals"]["P213"] != parent["totals"]["attachment"]:
        raise ValueError("P213 başlangıç toplamları uyuşmuyor")
    c = result["counts"]
    safe = (c["previous_physical_preserved"] == 12 and c["common_preserved"] == 208
            and c["active"] == c["active_preserved"] and c["role_controls_preserved"] == 4
            and c["wrong_change"] == c["false_proper"] == 0)
    return dict(**result, witness=source, controls_passed=safe, success=bool(safe and c["positive"] and c["negative"]),
                p213_run=ARCHIVE.name, baseline=parent["baseline"])
