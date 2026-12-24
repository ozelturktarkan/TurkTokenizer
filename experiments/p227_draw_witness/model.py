"""Rerank an existing nominal draw analysis when the observed event licenses it."""
from contextvars import ContextVar
from copy import copy
import json
import math
from pathlib import Path
import re

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from confidence_p21 import Gate
from r5.lexicon import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
FOLLOWING = ContextVar("p227_following_sentence", default="")
MARK = "p227_draw_witness"
PREFIX = [["VOICE_PASS", "VERB"], ["VN_IS", "NOUN"]]
BOUNDARIES = {".", "!", "?", ";", ":"}
COUNT = r"(?:\d+|bir|iki|üç|dört|beş|on|elli|yüz)"
DELIVERY = re.compile(r"(?:kazananlar|talihliler) (\w+) (?:\d{1,2} [\w’']+ )?teslim aldı(?:lar)?[.!]?")


def witness(words, index, following=""):
    """Only observed words and their order are available here."""
    if not lower(words[index]).startswith("çekiliş"):
        return None
    terms = tuple(map(lower, words))
    start = next((j+1 for j in range(index-1, -1, -1) if terms[j] in BOUNDARIES), 0)
    end = next((j for j in range(index+1, len(terms)) if terms[j] in BOUNDARIES), len(terms))
    left = " ".join(terms[start:index])
    right = " ".join(terms[index+1:end])
    target = terms[index]
    if (target in {"çekilişi", "çekilişini", "çekilişlerini"} and
            re.match(r"kazanan(?:lar)?\b|kazandı(?:lar)?\b", right)):
        return "çekilişi kazanan"
    if (target in {"çekilişle", "çekilişiyle"} and
            re.fullmatch(COUNT + r" (?:kişiye|talihliye|üyeye) (?:kumanya|hediye|ödül|bilet|otomobil|bisiklet) "
                         r"(?:verdi|vermiştir|verildi|dağıttı|dağıtıldı)", right)):
        return "çekilişle alıcıya verilen ödül"
    if (target == "çekiliş" and re.fullmatch(r"yarışması (?:düzenledi|düzenlendi)", right)
            and re.search(r"\bödül olarak (?:[\w’'-]+ |, ){1,22}sunan (?:benzer )?bir$", left)
            and not re.search(r"\b(?:ama|ancak|oysa|duyurdu|verdi|düzenledi|sundu)\b",
                              left.rsplit("ödül olarak ", 1)[-1])):
        return "ödül sunan çekiliş yarışması"
    if (target.endswith(("inde", "ında", "lerinde", "larında", "şte")) and
            re.search(r"\b(?:piyango|loto)(?: yılbaşı)?$", left) and
            re.fullmatch(r"(?:büyük )?ikramiye \d+(?: (?:bin|milyon|milyar))? (?:lira|tl)", right)):
        return "çekilişte açıklanan ikramiye"
    if (target == "çekiliş" and end >= len(terms)-1 and
            re.match(r"düzenlemek (?:üzere|için)\b", right) and
            re.search(r"\b" + COUNT + r" (?:örnek|model) için bir$", left) and
            not re.search(r"\b(?:yarışma\w*|turnuva\w*|çekiliş\w*)\b", left + " " + right)):
        product = re.match(r"^(\w+) üreticisi\b", left)
        delivery = DELIVERY.fullmatch(lower(following.strip()))
        if product and delivery and delivery[1] in {product[1]+"larını", product[1]+"lerini"}:
            return "sonraki cümlede kazananlara aynı ürünün teslimi"
    return None


def nominal_twin(key):
    root, pos, events, final = json.loads(key)
    if (root, pos, final) != ("çek", "VERB", "NOUN") or events[:2] != PREFIX:
        return None
    tail = events[2:]
    if any(tag != "-" or not m.startswith(("NUMBER_", "POSS_", "CASE_")) for m, tag in tail):
        return None
    return json.dumps(["çekiliş", "NOUN", tail, "NOUN"], ensure_ascii=False, separators=(",", ":"))


class DrawScorer:
    def __init__(self, parent):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P227:" + parent.model_id + ":" + digest(BASE/"model.py")

    def score(self, words, index, keys):
        s = self.parent.score(words, index, keys)
        if not keys or not witness(words, index, FOLLOWING.get()):
            return s
        top = min(range(len(keys)), key=lambda j: (-s.total[j], keys[j]))
        twin = nominal_twin(keys[top])
        if twin not in keys:
            return s
        j = keys.index(twin)
        # Give the witness precedence without inventing a large confidence margin.
        total, context = list(s.total), list(s.context)
        total[j] = math.nextafter(total[top], math.inf)
        context[j] = total[j] - s.local[j]
        return Scores(tuple(total), s.local, tuple(context))


class DrawRanker:
    def __init__(self, parent, scorer):
        self.parent = parent
        self.changed = checked_ranker(scorer)

    def choose(self, words, i, paths, codec):
        original = self.parent.choose(words, i, paths, codec)
        reason = witness(words, i, FOLLOWING.get())
        if not original or not reason:
            return original
        twin = nominal_twin(original["path"]["key"])
        if not twin or not any(p["key"] == twin and encodable(p, codec) for p in paths):
            return original
        new = self.changed.choose(words, i, paths, codec)
        if new["path"]["key"] != twin:
            raise ValueError("P185 ve P227 temel sıralamaları ayrıştı")
        return dict(new, **{MARK: reason})


class DrawGate(Gate):
    def __init__(self, original, cfg, frequencies):
        self.original, self.model, self.frequencies = original, cfg, frequencies

    def decide(self, raw, decision, done, can):
        if not decision or MARK not in decision:
            return self.original.decide(raw, decision, done, can)
        a = super().decide(raw, decision, done, can)
        if a["risk_score"] is not None:
            a["reason"] = "P227_ACCEPT" if a["accepted"] else "P227_BPE"
        return a


def overlay(parent):
    child = copy(parent)
    child.scorer = DrawScorer(parent.scorer)
    child.ranker = DrawRanker(parent.ranker, child.scorer)
    child.gate = None
    return child


def bind(child, parent, cfg, frequencies, path):
    if (cfg["a1"], cfg["a3"], cfg["parent_gate"]) != (
            child.a1_contract_id, child.scorer.model_id, parent.gate.model_id):
        raise ValueError("P227 A2 bileşen kimlikleri farklı")
    child.gate = BoundGate(DrawGate(parent.gate, cfg, frequencies), scorer_id=cfg["a3"],
                           a1_contract_id=cfg["a1"], model_id="P227-A2:" + digest(path))
