"""Rerank a semifinal draw when the preceding sentence groups the same countries."""
from contextlib import contextmanager
from contextvars import ContextVar
from copy import copy
from functools import lru_cache
import math
from pathlib import Path
import re

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from confidence_p21 import Gate
from experiments.p228_draw_money.model import NOUN, VERB
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p233_semifinal_draw"
COUNT = r"[1-9][0-9]*"
GROUPING = re.compile(
    rf"(?:(?:diğer|kalan) )?(?P<count>{COUNT}) ülke "
    rf"(?:{COUNT}\s*,\s*kalan [a-zçğıöşü]+(?:inde|ında|ünde|unda) ise {COUNT} ülke olmakla )?"
    rf"(?:{COUNT} gruba|gruplara) (?:bölünmüştür|bölündü|ayrılmıştır|ayrıldı)\.?"
)
SEMIFINAL = re.compile(
    rf"çekilişten sonra (?:ise )?(?:kalan )?(?P<count>{COUNT}) ülkenin (?:ise )?"
    r"yarı (?:- )?finallerde çıkış yapacağı (?:belirlendi|belirlenmiştir|belirlenmitir)(?: \.)?"
)
PREVIOUS_COUNT = ContextVar("p233_previous_grouped_country_count", default=None)


@lru_cache(maxsize=128)
def grouped_countries(text):
    match = GROUPING.fullmatch(" ".join(lower(text).split()))
    return match["count"] if match else None


@contextmanager
def preceding_sentence(text):
    token = PREVIOUS_COUNT.set(grouped_countries(text))
    try:
        yield
    finally:
        PREVIOUS_COUNT.reset(token)


def witness(words, index):
    count = PREVIOUS_COUNT.get()
    if count is None or index != 0 or not words or lower(words[0]) != "çekilişten":
        return False
    match = SEMIFINAL.fullmatch(" ".join(map(lower, words)))
    return match is not None and match["count"] == count


class SemifinalDrawScorer:
    def __init__(self, parent):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P233:" + parent.model_id + ":" + digest(BASE / "model.py")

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


class SemifinalDrawRanker:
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
            raise ValueError("P233 seçilen yol ile puan sırası farklı")
        return dict(after, **{MARK: True})


class SemifinalDrawGate(Gate):
    def __init__(self, parent, model, frequencies):
        self.parent, self.model, self.frequencies = parent, model, frequencies

    def decide(self, raw, decision, done, can):
        if not decision or not decision.get(MARK):
            return self.parent.decide(raw, decision, done, can)
        result = super().decide(raw, decision, done, can)
        if result["risk_score"] is not None:
            result["reason"] = "P233_ACCEPT" if result["accepted"] else "P233_BPE"
        return result


def overlay(parent):
    child = copy(parent)
    child.scorer = SemifinalDrawScorer(parent.scorer)
    child.ranker = SemifinalDrawRanker(parent.ranker, child.scorer)
    child.gate = None
    return child


def bind(child, parent, config, frequencies, path):
    if (config["a1"], config["a3"], config["parent_gate"]) != (
            child.a1_contract_id, child.scorer.model_id, parent.gate.model_id):
        raise ValueError("P233 A1/A3/A2 kimlikleri uyuşmuyor")
    child.gate = BoundGate(SemifinalDrawGate(parent.gate, config, frequencies), scorer_id=child.scorer.model_id,
                           a1_contract_id=child.a1_contract_id, model_id="P233-A2:" + digest(path))
