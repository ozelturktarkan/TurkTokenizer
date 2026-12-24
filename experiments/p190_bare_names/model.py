"""Additional evidence for P185's existing bare proper-name proposal."""
from copy import copy
from pathlib import Path

from a23.runtime import BoundGate
from experiments.p180_bulk_admission.run import read
from experiments.p184_compound_gate.model import Ranker, form, word
from experiments.p185_plural_owner import model as p185
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p190_name_evidence"
CHANNELS = ("documented_name", "name_frame")


def interior(words, i):
    # Use running text; headings and a sentence-initial capital have separate risks.
    return (i > 0 and words[i].isalpha() and words[i].istitle() and word(words[i-1])
            and any(word(s) and s[:1].islower() for s in words[max(0, i-2):i+3]))


def frames(words, i):
    for side, j in (("L", i-1), ("R", i+1)):
        if 0 <= j < len(words) and words[j].isalpha():
            yield side + "|" + words[j]


class Evidence:
    def __init__(self, table):
        self.names = table["names"]
        self.frames = table["frames"]

    def lookup(self, words, i):
        if not interior(words, i):
            return None
        raw = words[i]
        name = self.names.get(raw)
        if name:
            return dict(channel="documented_name", cue=raw, root=name["root"])
        for slot in frames(words, i):
            if slot in self.frames:
                return dict(channel="name_frame", cue=slot, root=form(raw))
        return None

    def attach(self, words, i, decision):
        if not decision:
            return decision
        path = decision["path"]
        if (path["root_pos"] != "PROPN" or path["final_pos"] != "PROPN" or path["events"]
                or len(path["parts"]) != 1 or path["parts"][0]["kind"] != "ROOT"):
            return decision
        hit = self.lookup(words, i)
        if not hit or path["root"] != hit["root"]:
            return decision
        return dict(decision, **{MARK: dict(hit, key=path["key"])})


def channel(old, decision):
    if old["accepted"] or old["reason"] != "P180_BPE" or not decision:
        return None
    witness = decision.get(MARK)
    if witness and witness["key"] == decision["path"]["key"]:
        return witness["channel"]
    return None


class Gate:
    def __init__(self, parent, enabled):
        self.parent = parent
        self.enabled = frozenset(enabled)

    def decide(self, raw, decision, done, can):
        old = self.parent.decide(raw, decision, done, can)
        hit = channel(old, decision)
        if hit in self.enabled:
            return dict(accepted=True, reason="P190_" + hit, risk_score=None, calibrated_probability=None)
        return old


def identity(parent):
    return dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, p185=parent.gate.model_id,
                implementation=digest(BASE / "model.py"))


def overlay(parent, directory):
    gate = read(directory / "gate.json")
    if (gate["identity"] != identity(parent) or gate["train_sha"] != digest(directory / "train.json")
            or not set(gate["enabled"]).issubset(CHANNELS)):
        raise ValueError("P190 kapısı, TRAIN veya P185 kimlikleri uyuşmuyor")
    child = copy(parent)
    child.ranker = Ranker(parent.ranker, Evidence(read(directory / "train.json")))
    child.gate = BoundGate(Gate(parent.gate.delegate, gate["enabled"]), scorer_id=parent.scorer.model_id,
                           a1_contract_id=parent.a1_contract_id, model_id="P190:" + digest(directory / "gate.json"))
    return child


def tokenizer(directory):
    return overlay(p185.tokenizer(), Path(directory))
