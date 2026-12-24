"""Withdraw only a P184 compound admission when local possessor number conflicts."""
from copy import copy
from functools import lru_cache
import json
from pathlib import Path

from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p176_poss_acc_refit.model import parse, target_id
from experiments.p184_compound_gate import model as p184
from stable_p21 import digest


BASE = Path(__file__).resolve().parent
PARENT = p184.BASE/"runs/20261201T133902430807Z"
MARK = "p185_plural_owner"
ADMISSION = "P184_P180_BPE/linked_pair"
VETO = "P185_PLURAL_OWNER_CONFLICT"
PL = ("NUMBER_PL", "-")
GEN = ("CASE_GEN", "-")
SING = ("POSS_3_SING", "-")
PLUR = ("POSS_3_PLUR", "-")


def plural_alternative(key):
    root, pos, events, end = parse(key)
    if pos == end == "NOUN" and events == (PL, SING):
        return json.dumps([root, pos, [PL, PLUR], end], separators=(",", ":"), ensure_ascii=False)
    return None


class Attachment:
    def __init__(self, evidence, ranker, gate):
        self.obs = evidence.obs
        self.ranker, self.gate = ranker, gate

    @lru_cache(maxsize=4096)
    def analyses(self, raw):
        native = self.obs.provider.candidates(raw)
        return {parse(p["key"]) for p in native["paths"]} if native["search_complete"] else set()

    def owner(self, words, j):
        if j < 0 or not p184.word(words[j]):
            return None
        raw = words[j]
        paths = self.analyses(raw)
        if p184.form(raw) == "onların" and ("o", "PRON", (PL, GEN), "PRON") in paths:
            return "pronoun"
        # Ordinary -ların/-lerin also has other parses. Require P181D's own
        # contextual choice and its admission guard, not just the surface ending.
        noun_gen = {p for p in paths if p[1] == p[3] == "NOUN" and p[2] == (PL, GEN)}
        if not noun_gen:
            return None
        native = self.obs.provider.candidates(raw)
        d = self.ranker.choose(words, j, native["paths"], self.obs.codec)
        if d and parse(d["path"]["key"]) in noun_gen and self.gate.decide(
                raw, d, native["search_complete"], encodable(d["path"], self.obs.codec))["accepted"]:
            return "nominal"
        return None

    def phrase(self, words, i):
        if i < 2 or not p184.word(words[i-1]):
            return None
        # Do not skip a possessed noun, a second genitive, a relative clause,
        # punctuation or a conjunction on the way from the owner to the head.
        inner = self.analyses(words[i-1])
        if not inner or not all(pos == end and pos in ("NOUN", "PROPN") and not events
                                for _, pos, events, end in inner):
            return None
        j = i-2
        owner_type = self.owner(words, j)
        if not owner_type and j > 0:
            adj = self.analyses(words[j]) if p184.word(words[j]) else set()
            if not any(p[1] == "ADJ" for p in adj) or not all(
                    pos == end and pos in ("ADJ", "NOUN", "ADV") and not events for _, pos, events, end in adj):
                return None
            j -= 1
            owner_type = self.owner(words, j)
        if not owner_type:
            return None
        tail = words[i+1:]
        if tail and p184.form(tail[0]) in ("var", "yok") and (
                len(tail) == 1 or tail[1] in (".", "!", "?") or tail[1][:1].isupper()):
            frame = "existential"
        elif j == 0 and tuple(tail) in ((), (".",), ("!",), ("?",)):
            frame = "standalone_np"
        else:
            return None
        return dict(owner=words[j], owner_index=j, owner_type=owner_type, frame=frame,
                    modifier=words[j+1] if i-j == 3 else None, compound_left=words[i-1])

    def attach(self, words, i, d):
        witness = d.get(p184.MARK) if d else None
        if not witness or witness["channel"] != "linked_pair" or i < 2:
            return d
        key = d["path"]["key"]
        other = plural_alternative(key)
        if not other or witness["key"] != key or words[i-1] != witness["left"]:
            return d
        phrase = self.phrase(words, i)
        if not phrase:
            return d
        ids = self.obs.ids(words[i], (key, other))
        if not ids or ids[0] != witness["suffix_id"] or target_id(d["path"], self.obs.codec, words[i]) != ids[0]:
            return d
        return dict(d, **{MARK: dict(phrase, key=key, singular_id=ids[0], rival=other, plural_id=ids[1])})


class Gate:
    def __init__(self, parent):
        self.parent = parent

    def decide(self, raw, decision, done, can):
        old = self.parent.decide(raw, decision, done, can)
        w = decision.get(MARK) if decision else None
        if old["accepted"] and old["reason"] == ADMISSION and w and w["key"] == decision["path"]["key"]:
            return dict(accepted=False, reason=VETO, risk_score=None, calibrated_probability=None)
        return old


def overlay(parent):
    """The same scorer and P184 ranker supply both arms of the comparison."""
    receipt_path = PARENT/"receipt.json"
    inputs = p184.read(BASE/"preparation.json")["inputs"]
    if digest(receipt_path) != inputs[receipt_path.relative_to(BASE.parents[1]).as_posix()]:
        raise ValueError("P184 temel makbuzu uyuşmuyor")
    expected = "P184:"+p184.read(receipt_path)["outputs"]["gate.json"]
    if parent.gate.model_id != expected or parent.gate.scorer_id != parent.scorer.model_id:
        raise ValueError("P184 temel kapısı veya A3 uyuşmuyor")
    result = copy(parent)
    evidence = Attachment(parent.ranker.evidence, parent.ranker.parent, parent.gate)
    result.ranker = p184.Ranker(parent.ranker, evidence)
    result.gate = BoundGate(Gate(parent.gate.delegate), scorer_id=parent.scorer.model_id,
                            a1_contract_id=parent.a1_contract_id,
                            model_id="P185:"+digest(BASE/"model.py")+":"+expected)
    return result


def tokenizer():
    return overlay(p184.tokenizer(PARENT))
