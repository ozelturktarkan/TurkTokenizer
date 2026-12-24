from collections import Counter
from pathlib import Path

from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p243_dative_witnesses import pilot as previous
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P243 = previous.BASE / "runs/20261212T102522287264Z"
AUDIT = ROOT / "research/p243-bosluksuz-virgul-train.json"


def verify_inputs():
    path = BASE / "preparation.json"
    for name, expected in read(path)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P244 girdisi değişti " + name)
    verified(P243 / "receipt.json", digest(previous.BASE / "preparation.json"), previous.OUTPUTS)
    return digest(path)


def panel():
    records = read(AUDIT)["records"]
    cases = []
    for r in records:
        position = r["comma_offset"] + 1
        original = r["original"]
        if not r["sentence"].startswith("," + r["right"], position - 1):
            raise ValueError("Özgün virgül konumu uyuşmuyor " + r["sid"])
        cases.append(dict(sid=r["sid"], text=r["sentence"], start=position, group=r["status"],
                          raw=r["right"], reference=r["ud"], expected_key=original["key"],
                          expected_ids=original["candidate"], baseline_ids=original["ids"],
                          baseline_route=original["route"], spaced=r["single_space"]))
    counts = Counter(c["group"] for c in cases)
    if len(cases) != 15 or counts["confirmed"] != 6 or counts["second_gate_rejection"] != 1:
        raise ValueError("Önceden incelenen 15 konum bulunamadı")
    ch, = (r for r in read(previous.AUDIT)["wiki"] if r["source_newdoc_title"] == "Chandrika Kumaratunga")
    if not ch["sentence"].startswith(",göreve gelir gelmez", ch["left_start"] - len(",göreve ")):
        raise ValueError("Chandrika yazımı veya hedef konumu değişti")
    cases.append(dict(sid=ch["source"] + "/" + str(ch["uncompressed_text_line"]),
                      text=ch["sentence"], start=ch["left_start"], group="chandrika", raw="gelir",
                      reference=ch["source_triplet"], expected_key=["gel","VERB",[["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"],
                      expected_ids=previous.VERB_IDS, baseline_ids=ch["final_ids"], baseline_route=ch["final_route"]))
    return cases
