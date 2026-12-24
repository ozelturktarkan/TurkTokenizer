import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals import pilot as p208
from experiments.p208_context_signals.lexicon import unmark
from experiments.p209_person_witness import pilot as p209
from experiments.p210_person_paths import pilot as p210
from stable_p21 import ROOT, digest
from .rules import day_evidence, extend

BASE = Path(__file__).resolve().parent
ARCHIVE = p210.BASE / "runs/20261206T173026455314Z"
OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")

# Pre-reviewed witness labels, for scoring only. Token offsets are zero-based.
DAYS = {("3.39.25",1), ("3.57.17",4), ("3.94.68",2), ("3.159.40",4),
        ("3.164.41",7), ("3.164.45",4), ("3.315.18",7)}
PERCENT = ("3.314.49",42)


def verify():
    prep = BASE / "preparation.json"
    for name, expected in p208.read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P211 girdisi değişti " + name)
    verified(ARCHIVE / "receipt.json", p210.verify(), p210.OUTPUTS)
    return digest(prep)


def panel():
    with (ARCHIVE / "decisions.jsonl").open(encoding="utf8") as stream:
        rows = list(map(json.loads, stream))
    indices = {(r["sentence"], r["token"]) for r in rows}
    tags = Counter(json.loads(r["reference"])[1] for r in rows)
    if (len(indices) != len(rows) or len(rows) != 313 or not (DAYS | {PERCENT}) <= indices
            or tags != {"PROPN":105, "NOUN":208} or len({r["word"] for r in rows}) != 56
            or len({r["document"] for r in rows}) != 92 or sum(r["person"] for r in rows) != 4):
        raise ValueError("P210 paneli veya kontrol konumları uyuşmuyor")
    if any(unmark(r["text"][r["start"]:r["end"]]) != r["word"] for r in rows):
        raise ValueError("Kaynak hedef aralığı uyuşmuyor")
    return rows


def measure(rows, pools, output, expected_days, percent_row):
    totals = {arm:Counter() for arm in ("P210","number_only","calendar")}
    checks = Counter()
    focus = []
    gained_docs = set()
    for row in rows:
        pool = pools[row["word"]]["inventory"]
        evidence = day_evidence(row["text"][:row["start"]], pool["proper"])
        previous = row["stance"], row["after"]
        naive = extend(*previous,evidence,strict=False)
        new = extend(*previous,evidence,strict=True)
        # References and pre-reviewed IDs are introduced only after prediction.
        gold = row["reference"]
        tag = json.loads(gold)[1]
        at = row["sentence"], row["token"]
        changed = new != previous
        correct = p210.physical(new[1],gold,pool)
        old_correct = p210.physical(previous[1],gold,pool)
        if old_correct != row["physical_after"]:
            raise ValueError("P210 fiziksel yol hesabı uyuşmuyor " + str(at))
        for name,(stance,paths) in (("P210",previous),("number_only",naive),("calendar",new)):
            p208.tally(totals[name],gold,{"stance":stance,"keys":paths},pool)
        checks["rows"] += 1
        checks["new_false_proper"] += int(changed and tag=="NOUN" and new[0]=="PROPN")
        checks["new_wrong_path"] += int(changed and len(new[1])==1 and new[1][0]!=gold)
        checks["prior_reference_lost"] += int(gold in previous[1] and gold not in new[1])
        checks["previously_abstaining_proper"] += int(tag=="PROPN" and previous[0]=="abstain")
        checks["new_physical"] += int(correct and not old_correct)
        if row["person"]:
            checks["people"] += 1
            checks["people_preserved"] += int(old_correct and correct and not changed)
        if at in expected_days:
            checks["days"] += 1
            checks["days_recognized"] += int(evidence.strict)
            gain = changed and previous[0]=="abstain" and correct
            checks["days_gained"] += int(gain)
            if gain:
                gained_docs.add(row["document"])
        else:
            checks["controls"] += 1
            checks["controls_preserved"] += int(not changed)
        if at == percent_row:
            checks["percent_blocked"] += int(
                evidence.loose and not evidence.strict and naive!=previous and new==previous
                and evidence.reason=="oran, işaret veya bileşik sayının parçası")
        record = dict(document=row["document"], sentence=row["sentence"],token=row["token"],
                      word=row["word"], text=row["text"],start=row["start"],end=row["end"],
                      reference=gold, before=previous, number_only=naive, calendar=new,
                      witness=asdict(evidence), correct_physical=correct,
                      physical_ids={k:pool["proper"][k] for k in new[1] if k in pool["proper"]})
        output.write(json.dumps(record, ensure_ascii=False)+"\n")
        if evidence.loose or at in expected_days or at==percent_row:
            focus.append(dict(sentence=row["sentence"],source=row["source"],expression=evidence.expression,
                              reason=evidence.reason, detected=evidence.strict, canonical=new[1],
                              physical=correct, changed=changed, naive=naive[0], calendar=new[0]))
    return dict(totals=totals, checks=checks, focus=focus, gained_documents=sorted(gained_docs))


def execute(out,tick):
    tick("P210 kararları ve P208 fiziksel kök ve ek yolları")
    rows = panel()
    pools = p208.read(p209.ARCHIVE / "by-form.json")
    tick("313 konumda yalın sayı ve gerçek gün bağı karşılaştırması")
    with (out / "decisions.jsonl").open("w",encoding="utf8") as output:
        result = measure(rows,pools,output,DAYS,PERCENT)
    c = result["checks"]
    result["success"] = (c["days_gained"]==c["days"]==7 and len(result["gained_documents"])==6
                         and c["people_preserved"]==c["people"]==4 and c["percent_blocked"]==1
                         and c["controls_preserved"]==c["controls"]==306
                         and c["previously_abstaining_proper"]==100 and c["new_false_proper"]==0
                         and c["new_wrong_path"]==0 and c["prior_reference_lost"]==0)
    return dict(**result, p210_run=ARCHIVE.name, baseline=p208.read(ARCHIVE/"result.json")["baseline"])
