"""Score the bare draw noun in an adjacent parenthetical gloss of kura."""
from copy import copy
import math
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from confidence_p21 import Gate
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p235_parenthetical_draw"
NOUN = '["çekiliş","NOUN",[],"NOUN"]'
VERB = '["çek","VERB",[["VOICE_PASS","VERB"],["VN_IS","NOUN"]],"NOUN"]'


def witness(words, index):
    if index < 2 or index + 2 >= len(words):
        return False
    return (words[index] == "çekiliş"
            and lower(words[index - 2]) == "kura"
            and words[index - 1] == "(" and words[index + 1] == ")"
            and lower(words[index + 2]) == "ile")


class ParentheticalDrawScorer:
    def __init__(self, parent):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P235:" + parent.model_id + ":" + digest(BASE / "model.py")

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


class ParentheticalDrawRanker:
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
            raise ValueError("P235 seçilen yol ile puan sırası farklı")
        return dict(after, **{MARK: True})


class ParentheticalDrawGate(Gate):
    def __init__(self, parent, model, frequencies):
        self.parent, self.model, self.frequencies = parent, model, frequencies

    def decide(self, raw, decision, done, can):
        if not decision or not decision.get(MARK):
            return self.parent.decide(raw, decision, done, can)
        result = super().decide(raw, decision, done, can)
        if result["risk_score"] is not None:
            result["reason"] = "P235_ACCEPT" if result["accepted"] else "P235_BPE"
        return result


def overlay(parent):
    child = copy(parent)
    child.scorer = ParentheticalDrawScorer(parent.scorer)
    child.ranker = ParentheticalDrawRanker(parent.ranker, child.scorer)
    child.gate = None
    return child


def bind(child, parent, config, frequencies, path):
    if (config["a1"], config["a3"], config["parent_gate"]) != (
            child.a1_contract_id, child.scorer.model_id, parent.gate.model_id):
        raise ValueError("P235 A1/A3/A2 kimlikleri uyuşmuyor")
    child.gate = BoundGate(ParentheticalDrawGate(parent.gate, config, frequencies), scorer_id=child.scorer.model_id,
                           a1_contract_id=child.a1_contract_id, model_id="P235-A2:" + digest(path))
