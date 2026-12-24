from collections import Counter

from context_p21 import prepare_text, signature
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p241_right_aorist.pilot import calibration_documents
from experiments.p242_dative_aorist.model import p241
from experiments.p244_comma_boundary import pilot as previous
from stable_p21 import ROOT, digest
from .model import ADJ, ADV, BASE

AUDIT = ROOT / "research/p244-geri-isim-bagi-train.json"
SCORES = ROOT / "research/p244-geri-vokal-ve-fiil-baglami.json"
P244 = previous.BASE / "runs/20261212T104741643777Z"
CALIB = p241.parent.CALIB
PLAN = p241.parent.GATE_PLAN
ADJ_IDS, ADV_IDS = [217299], [217302]


def verify_inputs():
    prep = BASE / "preparation.json"
    for name, expected in read(prep)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError("P245 girdi özeti değişti " + name)
    verified(P244 / "receipt.json", digest(previous.BASE / "preparation.json"), previous.OUTPUTS)
    return digest(prep)


def panel():
    audit = read(AUDIT)
    cases = []
    for r in audit["verified_nominal_examples"]:
        assert r["upos"] == "ADJ" and r["head_upos"] == "NOUN" and r["rel"] == "amod"
        ctx = prepare_text(r["text"])
        u, = (u for u in ctx.units if u.start == r["start"])
        head_index = u.index + int(r["next_id"] != r["head_id"]) + 1
        h, = (h for h in ctx.units if h.group == u.group and h.index == head_index)
        assert ctx.text[h.start:h.end] == r["head"]
        cases.append(dict(sid=r["sid"], doc=r["doc"], text=ctx.text, start=u.start, group="noun",
                          head=r["head"], head_start=h.start, expected=ADJ, ids=ADJ_IDS))
    controls = {(r["sid"],r["start"]):r for r in read(SCORES)["rows"] if r["group"] != "vokal"}
    for c in audit["controls"]:
        r = controls[(c["sid"],c["start"])]
        assert r["winner"] == "ADV" and r["ids"] == c["ids"] == ADV_IDS and r["route"] == "MORPH"
        cases.append(dict(sid=r["sid"], doc=r["doc"], text=r["text"], start=r["start"],
                          group="adverb", expected=ADV, ids=ADV_IDS))
    hard, = (r for r in audit["ambiguous_or_counterexamples"]["native"] if r["sid"] == "3.247.38")
    assert hard["tag"] == "geri+Adverb" and hard["text"][hard["start"]-8:].startswith("gerisin geri masaya dönmüş")
    cases.append(dict(sid=hard["sid"], doc=hard["doc"], text=hard["text"], start=hard["start"],
                      group="motion", expected=ADV, ids=ADV_IDS))
    signatures = {signature(prepare_text(c["text"])) for c in cases}
    if (Counter(c["group"] for c in cases) != dict(noun=9, adverb=14, motion=1)
            or len(signatures) != len(cases) or len({c["sid"] for c in cases}) != len(cases)
            or any(c["text"][c["start"]:c["start"]+4] != "geri" for c in cases)):
        raise ValueError("P245 panel kimliği veya hedef konumu uyuşmuyor")
    return cases


def partitions(cases):
    plan = read(PLAN)
    fit, hold = calibration_documents(plan, read(p241.P240 / "gate.json"))
    if ({c["doc"] for c in cases if c["doc"]} & (fit | hold)
            or {signature(prepare_text(c["text"])) for c in cases} & set(plan["context_by_id"].values())):
        raise ValueError("P245 paneli ile CALIB örtüşüyor")
    return plan, fit, hold
