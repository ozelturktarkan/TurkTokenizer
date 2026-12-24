"""Rerank a lottery draw when the purchased tickets are checked for a prize."""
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
from experiments.p233_semifinal_draw.model import preceding_sentence as semifinal_context
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p234_lottery_tickets"
QUANTITY = r"[1-9][0-9]*(?: bin| milyon)?"
PURCHASE = re.compile(
    rf"(?:tam )?(?P<count>{QUANTITY})(?: tane)? "
    r"(?:-\s*[0-9]+ tane binlik seri oluyor(?: herhâlde)?\s*-\s*)?"
    r"mill[îi] piyango bileti (?:almış|aldı)"
    r"(?:, kıymış parasına, almış, parası var sonuçta)?[.!]?"
)
# Anaphoric transfer to the employees, their check of the tickets, and a prize
# attributed to a ticket in that batch. A negative outcome is still a draw.
CHECKED_TICKETS = re.compile(
    r"çekilişten sonra (?:(?:- kasaya kilitlemiş onları - vermiş elemanlarına|"
    r"onları elemanlarına (?:verdi|vermiş)|biletleri elemanlarına (?:verdi|vermiş)) "
    r"(?:, demiş ki : “ bunlara bir bakın \. ” |[.,] )"
    r"elemanlar (?:toplanmış , )?biletleri (?:tek tek )?(?:girmiş|kontrol etmiş) , |bu |aynı )"
    rf"(?:tam )?(?P<count>{QUANTITY}) bilet (?:taranmış|tarandı) , "
    r"(?:son [1-9][0-9]* rakamına )?ikramiye çıkan bilet (?:bile )?(?:yok|var|yoktu|vardı)(?: \.)?"
)
TICKET_COUNT = ContextVar("p234_purchased_ticket_count", default=None)


@lru_cache(maxsize=128)
def purchase_count(text):
    match = PURCHASE.fullmatch(" ".join(lower(text).split()))
    return match["count"] if match else None


@contextmanager
def preceding_sentence(text):
    with semifinal_context(text):
        token = TICKET_COUNT.set(purchase_count(text))
        try:
            yield
        finally:
            TICKET_COUNT.reset(token)


def witness(words, index):
    count = TICKET_COUNT.get()
    if count is None or not 0 <= index < len(words) or lower(words[index]) != "çekilişten":
        return False
    if tuple(map(lower, words[:index])) not in ((), ("yıl", "başında")):
        return False
    match = CHECKED_TICKETS.fullmatch(" ".join(map(lower, words[index:])))
    return match is not None and match["count"] == count


class TicketDrawScorer:
    def __init__(self, parent):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P234:" + parent.model_id + ":" + digest(BASE / "model.py")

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


class TicketDrawRanker:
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
            raise ValueError("P234 seçilen yol ile puan sırası farklı")
        return dict(after, **{MARK: True})


class TicketDrawGate(Gate):
    def __init__(self, parent, model, frequencies):
        self.parent, self.model, self.frequencies = parent, model, frequencies

    def decide(self, raw, decision, done, can):
        if not decision or not decision.get(MARK):
            return self.parent.decide(raw, decision, done, can)
        result = super().decide(raw, decision, done, can)
        if result["risk_score"] is not None:
            result["reason"] = "P234_ACCEPT" if result["accepted"] else "P234_BPE"
        return result


def overlay(parent):
    child = copy(parent)
    child.scorer = TicketDrawScorer(parent.scorer)
    child.ranker = TicketDrawRanker(parent.ranker, child.scorer)
    child.gate = None
    return child


def bind(child, parent, config, frequencies, path):
    if (config["a1"], config["a3"], config["parent_gate"]) != (
            child.a1_contract_id, child.scorer.model_id, parent.gate.model_id):
        raise ValueError("P234 A1/A3/A2 kimlikleri uyuşmuyor")
    child.gate = BoundGate(TicketDrawGate(parent.gate, config, frequencies), scorer_id=child.scorer.model_id,
                           a1_contract_id=child.a1_contract_id, model_id="P234-A2:" + digest(path))
