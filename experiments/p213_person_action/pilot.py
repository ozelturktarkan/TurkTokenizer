import json
from collections import Counter, defaultdict
from pathlib import Path

from stable_p21 import ROOT, digest
from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals import pilot as p208
from experiments.p208_context_signals.signals import view
from experiments.p209_person_witness import pilot as p209
from experiments.p210_person_paths.pilot import physical
from experiments.p210_person_paths.rules import Morphology
from experiments.p212_full_name import pilot as p212
from .rules import candidates, decide, given_names, pair_bank

BASE = Path(__file__).resolve().parent
ARCHIVE = p212.BASE / "runs/20261206T180525220339Z"
OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")

# These judgments describe the actor of the local action, independently of
# whether the archived reference describes a proper noun. Used only after inference.
POSITIVE = ("3.65.3", 13)
CONTROLS = {("3.65.11", 8): "Şenol Güneş’in hatalarıyla oynadık",
            ("3.138.97", 5): "Yılmaz Güney’e bir film çektim",
            ("3.140.7", 18): "Gülden Kale’yi … ayrı tuttu",
            ("3.105.4", 0): "Güneş’in Aslan burcuna geçmesiyle"}


def verify():
    prep = BASE / "preparation.json"
    for name, expected in p208.read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P213 girdisi değişti " + name)
    verified(ARCHIVE / "receipt.json", p212.verify(), p212.OUTPUTS)
    return digest(prep)


def panel():
    with (ARCHIVE / "decisions.jsonl").open(encoding="utf8") as stream:
        rows = list(map(json.loads, stream))
    positions = {(r["sentence"], r["token"]) for r in rows}
    if (len(positions) != len(rows) or len(rows) != 313 or not (set(CONTROLS) | {POSITIVE}) <= positions
            or len({r["document"] for r in rows}) != 92 or len({r["word"] for r in rows}) != 56):
        raise ValueError("P212 panel üyeliği uyuşmuyor")
    return rows


def measure(rows, contexts, pools, names, donors, morph, stream):
    totals = {arm: Counter() for arm in ("P212", "window", "attachment")}
    counts = Counter()
    branches = Counter()
    focus = []
    changes = []
    for row, (left, right) in zip(rows, contexts, strict=True):
        pool = pools[row["word"]]["inventory"]
        before = row["current"]
        window, new, clue = decide(before, left, right, pool, names, donors, morph)
        gold = row["reference"]
        tag = json.loads(gold)[1]
        old_correct = physical(before[1], gold, pool)
        correct = physical(new[1], gold, pool)
        old_ids = {k: pool["proper"][k] for k in before[1] if k in pool["proper"]}
        ids = {k: pool["proper"][k] for k in new[1] if k in pool["proper"]}
        if old_correct != row["physical_correct"] or old_ids != row["proper_ids"]:
            raise ValueError("P212 yol veya fiziksel ID kaydı uyuşmuyor")
        for arm, (stance, keys) in (("P212", before), ("window", window), ("attachment", new)):
            p208.tally(totals[arm], gold, dict(stance=stance, keys=keys), pool)
        changed = new != before
        at = row["sentence"], row["token"]
        counts["rows"] += 1
        counts["prior_preserved"] += int(old_correct and correct and not changed and old_ids == ids)
        counts["active"] += int(before[0] != "abstain")
        counts["active_preserved"] += int(before[0] != "abstain" and not changed and old_ids == ids)
        counts["common_preserved"] += int(tag == "NOUN" and not changed)
        counts["new_false_proper"] += int(changed and tag == "NOUN" and new[0] == "PROPN")
        counts["new_wrong_path"] += int(changed and not correct)
        counts["new_correct_path"] += int(changed and correct)
        if clue["link"]:
            branches[clue["link"] + "/cue"] += 1
            branches[clue["link"] + "/gain"] += int(changed and correct)
        detail = dict(document=row["document"], sentence=at[0], token=at[1], word=row["word"],
                      text=row["text"], start=row["start"], end=row["end"], reference=gold,
                      previous=before, window=window, current=new, evidence=clue,
                      physical_correct=correct, proper_ids=ids)
        stream.write(json.dumps(detail, ensure_ascii=False) + "\n")
        name = CONTROLS.get(at)
        if at == POSITIVE:
            name = "Şenol Güneş’in çalıştırdığı Trabzonspor"
            counts["positive_gain"] += int(changed and correct and clue["link"] == "genitive_relative")
        if at in CONTROLS:
            counts["role_controls"] += 1
            counts["role_controls_preserved"] += int(not changed and not clue["link"])
        if name:
            focus.append(dict(name=name, sentence=at[0], before=before[0], window=window[0], after=new[0],
                              cue=clue["link"], verb=clue["verb"], reason=clue["reason"], ids=ids))
        if changed:
            changes.append(dict(sentence=at[0], token=at[1], word=row["word"], correct=correct, link=clue["link"]))
    return dict(totals=totals, counts=counts, branches=branches, focus=focus, changes=changes)


def execute(out, tick):
    rows = panel()
    contexts = [view(r["text"], r["start"], r["end"], r["word"]) for r in rows]
    pools = p208.read(p209.ARCHIVE / "by-form.json")
    wanted = defaultdict(set)
    for r, (left, _) in zip(rows, contexts):
        if r["current"][0] == "abstain":
            for first, stem in candidates(left, pools[r["word"]]["inventory"]).values():
                wanted[first].add(stem)
    tick("Ön ad sözlüğü ve panel dışı TRAIN belgelerindeki ad çiftleri")
    names = given_names()
    donors = pair_bank(rows, wanted, p208.read(p209.PLAN))
    tick("313 konumda eylem yakınlığı ve yerel özne bağı")
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        result = measure(rows, contexts, pools, names, donors, Morphology(), stream)
    parent = p208.read(ARCHIVE / "result.json")
    if result["totals"]["P212"] != parent["totals"]["P212"]:
        raise ValueError("P212 başlangıç toplamları uyuşmuyor")
    c = result["counts"]
    safe = (c["prior_preserved"] == 12 and c["common_preserved"] == 208 and
            c["active"] == c["active_preserved"] and c["role_controls"] == c["role_controls_preserved"] == 4
            and c["new_false_proper"] == c["new_wrong_path"] == 0)
    return dict(**result, controls_passed=safe, success=safe and c["positive_gain"] == 1,
                baseline=parent["baseline"], p212_run=ARCHIVE.name)
