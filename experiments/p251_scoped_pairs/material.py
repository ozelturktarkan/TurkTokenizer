"""Use the complete receipted P250 panel, with original P244 sentence IDs."""
from collections import Counter

from experiments.p198_input_lm.data import read, records
from experiments.p198_input_lm.run import verified
from experiments.p250_regression import pilot as previous
from experiments.p250_regression.material import decisions
from stable_p21 import ROOT, digest
from .model import BASE

P250 = previous.BASE / "runs/20261215T024930610319Z"


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT / name) != sha:
            raise ValueError("P251 girdisi değişti " + name)
    verified(P250 / "receipt.json", digest(previous.BASE / "preparation.json"), previous.OUTPUTS)
    return digest(prep)


def panel():
    expected = read(P250 / "result.json")
    if not expected["p185_match"]:
        raise ValueError("P250 tabanı doğrulanmadı")
    full = {c["sid"]: c["input_ids_p244"] for c in decisions("P244")}
    seen, locations, items = set(), set(), []
    counts, groups = Counter(), Counter()
    for cached in records(P250 / "paired.jsonl.gz"):
        text = cached["text"]
        if text in seen:
            raise ValueError("P250 metni yinelendi")
        seen.add(text)
        checks = cached["checks"]
        for check in checks:
            groups[check["family"]] += 1
            if check["family"] == "P244":
                check["sentence_ids"] = full[check["sid"]]
        for row in cached["dev"]:
            location = row["id"], row["token"]
            if location in locations or text[row["start"]:row["end"]] != row["raw"]:
                raise ValueError("P250 kaynak konumu farklı " + row["id"])
            locations.add(location)
            counts[row["P185"]["state"] + "->" + row["P249"]["state"]] += 1
        items.append(dict(text=text, dev=cached["dev"], checks=checks))
    if (len(items) != 2479 or len(locations) != 23478 or counts != expected["transitions"]
            or groups != dict(P185=4, P241=44, P243=18, P244=16, P246=378, P249=59, draft=20)):
        raise ValueError("P250 karşılaştırma paneli değişti")
    return items
