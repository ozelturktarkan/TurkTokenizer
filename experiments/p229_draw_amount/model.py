"""Prefer the existing ablative noun analysis in a contiguous monetary-prize phrase."""
from copy import copy
import math
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from confidence_p21 import Gate
from experiments.p228_draw_money.model import NOUN, VERB
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p229_amount_prize"
SCALES = {"bin", "milyon", "milyar"}
CURRENCIES = {"dolar", "lira", "avro"}


def witness(words, index):
    if lower(words[index]) != "çekilişten":
        return False
    if index and lower(words[index - 1]) in {"geri", "askeri", "askerî", "taktik", "stratejik"}:
        return False
    tail = tuple(lower(w) for w in words[index + 1:index + 6])
    if len(tail) < 4 or tail[0] != "kazandığı":
        return False
    amount = tail[1]
    if not (amount.isascii() and amount.isdecimal() and amount[0] != "0"):
        return False
    currency = 3 if tail[2] in SCALES else 2
    return len(tail) > currency + 1 and tail[currency] in CURRENCIES and tail[currency + 1] == "ödülünü"


class AmountScorer:
    def __init__(self, parent):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P229:" + parent.model_id + ":" + digest(BASE / "model.py")

    def score(self, words, index, keys):
        scores = self.parent.score(words, index, keys)
        if not witness(words, index) or VERB not in keys or NOUN not in keys:
            return scores
        first = min(range(len(keys)), key=lambda i: (-scores.total[i], keys[i]))
        if keys[first] != VERB:
            return scores
        noun = keys.index(NOUN)
        total, context = list(scores.total), list(scores.context)
        total[noun] = math.nextafter(total[first], math.inf)
        context[noun] = total[noun] - scores.local[noun]
        return Scores(tuple(total), scores.local, tuple(context))


class AmountRanker:
    def __init__(self, parent, scorer):
        self.parent = parent
        self.ranker = checked_ranker(scorer)

    def choose(self, words, index, paths, codec):
        before = self.parent.choose(words, index, paths, codec)
        if not before or before["path"]["key"] != VERB or not witness(words, index):
            return before
        if not any(p["key"] == NOUN and encodable(p, codec) for p in paths):
            return before
        after = self.ranker.choose(words, index, paths, codec)
        if after["path"]["key"] != NOUN:
            raise ValueError("P229 seçilen yol ile puan sırası farklı")
        return dict(after, **{MARK: True})


class AmountGate(Gate):
    def __init__(self, parent, model, frequencies):
        self.parent, self.model, self.frequencies = parent, model, frequencies

    def decide(self, raw, decision, done, can):
        if not decision or not decision.get(MARK):
            return self.parent.decide(raw, decision, done, can)
        result = super().decide(raw, decision, done, can)
        if result["risk_score"] is not None:
            result["reason"] = "P229_ACCEPT" if result["accepted"] else "P229_BPE"
        return result


def overlay(parent):
    child = copy(parent)
    child.scorer = AmountScorer(parent.scorer)
    child.ranker = AmountRanker(parent.ranker, child.scorer)
    child.gate = None
    return child


def bind(child, parent, config, frequencies, path):
    if (config["a1"], config["a3"], config["parent_gate"]) != (
            child.a1_contract_id, child.scorer.model_id, parent.gate.model_id):
        raise ValueError("P229 A1/A3/A2 kimlikleri uyuşmuyor")
    child.gate = BoundGate(AmountGate(parent.gate, config, frequencies), scorer_id=child.scorer.model_id,
                           a1_contract_id=child.a1_contract_id, model_id="P229-A2:" + digest(path))
