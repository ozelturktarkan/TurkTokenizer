"""P209 is a filter on archived diagnostic votes, with no production decisions."""
from collections import Counter
from pathlib import Path
import json

from experiments.p208_context_signals import pilot as p208
from experiments.p208_context_signals.signals import merged, root, vote
from experiments.p198_input_lm.run import verified
from stable_p21 import ROOT, digest
from .evidence import collect, witnesses

BASE = Path(__file__).resolve().parent
ARCHIVE = p208.BASE / "runs/20261206T151537566978Z"
PLAN = ROOT / "results_architecture_p25/document-plan.json"
OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")


def verify():
    manifest = BASE / "preparation.json"
    for filename, expected in p208.read(manifest)["inputs"].items():
        if digest(ROOT / filename) != expected:
            raise ValueError("P209 girdisi değişti " + filename)
    verified(ARCHIVE / "receipt.json", p208.verify(), p208.OUTPUTS)
    return digest(manifest)


def outcome(old, supported):
    if old["stance"] == "PROPN" and not supported:
        return vote(reason="bağlı unvan veya meslek tanığı yok")
    return old


def panel():
    with (ARCHIVE / "decisions.jsonl").open(encoding="utf8") as stream:
        rows = [json.loads(line) for line in stream]
    totals = Counter((r["decisions"]["person"]["stance"], root(r["reference"])[1]) for r in rows)
    if (len({(r["document"],r["id"],r["token"]) for r in rows}) != len(rows)
            or totals != {("PROPN","PROPN"):4, ("PROPN","NOUN"):3,
                          ("abstain","PROPN"):101, ("abstain","NOUN"):205}
            or len({r["input"] for r in rows}) != 56 or len({r["document"] for r in rows}) != 92):
        raise ValueError("P208 paneli veya dört doğru ve üç yanlış desteğin paydası değişti")
    return rows


def measure(rows, pools, bank, overlap, out):
    metrics = {arm:Counter() for arm in ("P208", "same_sentence", "other_document", "P209",
                                        "including_unassigned", "combined_before", "combined_after")}
    checks = Counter()
    focus = []
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for r in rows:
            old = r["decisions"]["person"]
            local, external, unassigned = witnesses(r["text"], r["start"], r["end"], r["input"],
                                                   r["document"], old, bank, overlap)
            new = outcome(old, bool(local or external))
            diagnostic = outcome(old, bool(local or external or unassigned))
            combined = merged(new, r["decisions"]["coordination"])
            previous_combined = r["decisions"]["combined"]
            arms = dict(P208=old, same_sentence=outcome(old, bool(local)), other_document=outcome(old, bool(external)),
                        P209=new, including_unassigned=diagnostic,
                        combined_before=previous_combined, combined_after=combined)
            gold = r["reference"]
            inventory = pools[r["input"]]["inventory"]
            for name, decision in arms.items():
                p208.tally(metrics[name], gold, decision, inventory)
            active = old["stance"] == "PROPN"
            if active:
                if root(gold)[1] == "PROPN":
                    checks["correct_before"] += 1
                    checks["correct_retained"] += int(new == old and gold in new["keys"])
                else:
                    checks["false_before"] += 1
                    checks["false_abstained"] += int(new["stance"] == "abstain")
            else:
                checks["controls"] += 1
                checks["controls_preserved"] += int(new == old and combined == previous_combined)
            evidence = dict(local=local, other_document=external, no_document_id=unassigned)
            audit = {k:r[k] for k in ("document","id","token","text","start","end","input","reference")}
            stream.write(json.dumps(dict(**audit, arms=arms, evidence=evidence), ensure_ascii=False) + "\n")
            if active:
                focus.append(dict(document=r["document"], sentence=r["id"], target=r["input"],
                                  anchor=old["evidence"][0]["anchor"], tag=root(gold)[1],
                                  stance=new["stance"], supplemental=diagnostic["stance"],
                                  paths=len(new["keys"]), reference_present=gold in new["keys"], evidence=evidence))
    passed = (checks["correct_retained"] == checks["correct_before"] == 4 and
              checks["false_abstained"] == checks["false_before"] == 3 and
              checks["controls_preserved"] == checks["controls"] == 306)
    return dict(metrics=metrics, checks=checks, focus=focus, passed=passed)


def execute(out, tick):
    tick("P208 adayları, yedi karar ve diğer 306 konum")
    rows = panel()
    tick("Tanıklar için hedef belgelerin içerik karşılaştırması")
    bank, overlap = collect(rows, p208.read(PLAN), tick)
    tick("Aynı cümle, başka belge ve iki kaynağın birlikte karşılaştırılması")
    result = measure(rows, p208.read(ARCHIVE / "by-form.json"), bank, overlap, out)
    return dict(**result, archive=ARCHIVE.name, baseline=p208.read(ARCHIVE / "result.json")["p185"])
