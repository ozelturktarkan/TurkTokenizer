import json
from collections import Counter
from pathlib import Path

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals import pilot as p208
from experiments.p208_context_signals.signals import root, view
from experiments.p209_person_witness import pilot as p209
from stable_p21 import ROOT, digest
from .rules import Morphology, narrow, shortest

BASE = Path(__file__).resolve().parent
ARCHIVE = p209.BASE / "runs/20261206T153115468328Z"
OUTPUTS = ("run.json", "decisions.jsonl", "result.json", "SONUC.md")
FOCUS = {"Fatih Terim":("3.101.16","terimi"), "haber grupları":("2.1.2285","grupları"),
         "Çin ve çini · ülke":("3.283.9","çini"), "Çin ve çini · malzeme":("3.355.32","çini")}


def verify():
    prep = BASE / "preparation.json"
    for name, sha in p208.read(prep)["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P210 girdisi değişti " + name)
    verified(ARCHIVE/"receipt.json", p209.verify(), p209.OUTPUTS)
    return digest(prep)


def panel():
    with (ARCHIVE/"decisions.jsonl").open(encoding="utf8") as stream:
        rows = list(map(json.loads, stream))
    stances = Counter((root(r["reference"])[1],r["arms"]["P209"]["stance"]) for r in rows)
    if (stances != {("PROPN","PROPN"):4, ("PROPN","abstain"):101, ("NOUN","abstain"):208}
            or len({(r["document"],r["id"],r["token"]) for r in rows}) != 313
            or len({r["input"] for r in rows}) != 56 or len({r["document"] for r in rows}) != 92):
        raise ValueError("P209 panelinin paydaları uyuşmuyor")
    return rows


def physical(keys, gold, pool):
    return keys == [gold] and len(pool["proper"].get(gold, ())) == 1


def measure(rows, pools, morph, out):
    counts = Counter()
    oracle = Counter()
    metrics = {k:Counter() for k in ("before","short","context")}
    focus, people = {}, []
    with (out/"decisions.jsonl").open("w",encoding="utf8") as stream:
        for r in rows:
            person, base = r["arms"]["P209"], r["arms"]["combined_after"]
            old = base["keys"]
            left,right = view(r["text"],r["start"],r["end"],r["input"])
            new, reason, witness = narrow(person,base,left,right,morph)
            active = person["stance"] == "PROPN"
            short = shortest(old) if active else old
            if not set(new).issubset(old) or (bool(new) != bool(old)):
                raise ValueError("Karar veya fiziksel yol kapsamı değişti")
            # Gold is used only after inference. The oracle comparison below is
            # explicitly diagnostic and is not an input to any selection arm.
            gold = r["reference"]
            pool = pools[r["input"]]["inventory"]
            counts["rows"] += 1
            if active:
                counts["people"] += 1
                counts["gold_retained"] += int(gold in new)
                counts["people_physical_before"] += int(physical(old,gold,pool))
                counts["people_physical_after"] += int(physical(new,gold,pool))
                counts["people_physical_short"] += int(physical(short,gold,pool))
            else:
                counts["controls"] += 1
                counts["untouched"] += int(new == old)
            lost = gold in old and gold not in new
            wrong = new != old and len(new)==1 and new[0] != gold
            counts["lost_reference"] += int(lost)
            counts["new_wrong_single"] += int(wrong)
            for arm, keys in (("before",old),("short",short),("context",new)):
                p208.tally(metrics[arm],gold,dict(stance=base["stance"],keys=keys),pool)
            same_root_short = None
            if root(gold)[1] == "PROPN":
                same_root = [k for k in pool["proper"] if root(k) == root(gold)]
                if gold not in same_root:
                    raise ValueError("Aynı köklü arşiv referansı eksik " + r["id"])
                same_root_short = shortest(same_root)
                category = "discarded" if gold not in same_root_short else (
                    "unique" if len(same_root_short)==1 else "tied")
                oracle[category] += 1
            detail = dict(sentence=r["id"], token=r["token"], word=r["input"],
                          source=r["text"][r["start"]:r["end"]], stance=base["stance"],
                          person=active, reference=gold, before=old, shortest=short, after=new,
                          reason=reason, witness=witness, noun_reference_in_pool=gold in pool["noun"],
                          physical_after=physical(new,gold,pool))
            if active:
                people.append(detail)
            for label, locator in FOCUS.items():
                if (r["id"], r["input"]) == locator:
                    if label in focus:
                        raise ValueError("Yinelenen kontrol " + label)
                    focus[label] = detail
            ids = {k:pool["proper"][k] for k in old if k in pool["proper"]}
            stream.write(json.dumps(dict(**detail, document=r["document"],text=r["text"],
                                     start=r["start"],end=r["end"],physical_by_key=ids,
                                     oracle_shortest=same_root_short),ensure_ascii=False)+"\n")
    return dict(counts=counts, metrics=metrics, oracle=oracle, people=people, focus=focus)


def execute(out, tick):
    tick("P209 konumları ve P208 fiziksel yolları")
    rows = panel()
    pools = p208.read(p209.ARCHIVE/"by-form.json")
    tick("Dört kişi adı, 309 kontrol ve kısa zincir karşılaştırması")
    result = measure(rows,pools,Morphology(),out)
    if result["focus"].keys() != FOCUS.keys() or sum(result["oracle"].values()) != 105:
        raise ValueError("Örnek kontrolleri veya tanısal payda eksik")
    c = result["counts"]
    control = result["focus"]["haber grupları"]
    if not control["noun_reference_in_pool"] or json.loads(control["reference"]) != [
            "grup", "NOUN", [["NUMBER_PL","-"],["POSS_3_SING","-"]], "NOUN"]:
        raise ValueError("Haber grupları kontrolünün özgün NOUN yolu eksik")
    fatih = result["focus"]["Fatih Terim"]
    result["success"] = (fatih["physical_after"] and c["gold_retained"]==4 and
                         c["people_physical_after"]>c["people_physical_before"] and
                         c["untouched"]==c["controls"]==309 and not c["lost_reference"]
                         and not c["new_wrong_single"] and control["after"]==control["before"])
    return dict(**result, p209_run=ARCHIVE.name, baseline=p208.read(ARCHIVE/"result.json")["baseline"])
