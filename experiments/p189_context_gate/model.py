"""Open a soft P185 rejection only for a replicated, calibrated local context."""
from copy import copy
from pathlib import Path

from a23.runtime import BoundGate
from experiments.p176_poss_acc_refit.model import ACC, POSS, parse, target_id
from experiments.p180_bulk_admission.run import read
from experiments.p182_object_scope.model import Observations, pair
from experiments.p184_compound_gate.model import Ranker, form
from experiments.p185_plural_owner import model as p185
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p189_context_witness"
CHANNEL = {"L": POSS, "R": ACC}
MIN_DOCS = 3


def neighbors(words, i):
    raw = words[i]
    for direction, j in (("L", i - 1), ("R", i + 1)):
        if 0 <= j < len(words) and words[j].isalpha():
            yield direction, words[j], raw + "|" + direction + "|" + form(words[j])


class Evidence:
    def __init__(self, parent, table):
        self.obs = Observations(parent.analyzer, parent.codec)
        self.table = table

    def attach(self, words, i, decision):
        if not decision or not words[i].isalpha():
            return decision
        key = decision["path"]["key"]
        keys = pair(key)
        if not keys:
            return decision
        matches = []
        for direction, raw, slot in neighbors(words, i):
            row = self.table.get(slot)
            if not row:
                continue
            # An independently replicated opposite reading blocks both directions.
            if row["key"] != key:
                return decision
            tags, verbs, _ = self.obs.hints(raw)
            if (direction == "L" and set(tags) & {"NOUN", "PROPN", "PRON"}) or (direction == "R" and verbs):
                matches.append((slot, row))
        if not matches:
            return decision
        slot, row = matches[0]
        ids = self.obs.ids(words[i], keys)
        if (not ids or row["affix"] != ids[keys.index(key)]
                or target_id(decision["path"], self.obs.codec, words[i]) != row["affix"]):
            return decision
        return dict(decision, **{MARK: dict(slot=slot, key=key, affix=row["affix"],
                                            channel=parse(key)[2][-1][0])})


def channel(old, decision):
    if old["accepted"] or old["reason"] != "P180_BPE" or not decision or p185.MARK in decision:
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
            return dict(accepted=True, reason="P189_" + hit, risk_score=None, calibrated_probability=None)
        return old


def identity(parent):
    return dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, parent_gate=parent.gate.model_id,
                implementation=digest(BASE / "model.py"))


def overlay(parent, out):
    recipe = read(out / "gate.json")
    if recipe["identity"] != identity(parent) or recipe["table"] != digest(out / "train-context.json"):
        raise ValueError("P189 A1/A3/A2 veya TRAIN sözlüğü uyuşmuyor")
    if not set(recipe["enabled"]).issubset(CHANNEL.values()):
        raise ValueError("Bilinmeyen P189 kabul kolu")
    child = copy(parent)
    child.ranker = Ranker(parent.ranker, Evidence(parent, read(out / "train-context.json")))
    child.gate = BoundGate(Gate(parent.gate.delegate, recipe["enabled"]), scorer_id=parent.scorer.model_id,
                           a1_contract_id=parent.a1_contract_id, model_id="P189:" + digest(out / "gate.json"))
    return child


def tokenizer(out):
    return overlay(p185.tokenizer(), Path(out))
