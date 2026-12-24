"""Use frozen neighbour outputs to score the existing bare noun in geri vokal yap-."""
from contextvars import ContextVar
import json
import math
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.model import shift
from experiments.p245_geri_nominal.model import ADJ as GERI, NominalTokenizer
from experiments.p247_vocal_yap.model import verb_use
from experiments.p248_vocal_candidate.model import NOUN, window
from pipeline_p21 import emit
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p249_vocal_noun"
ADJECTIVE = '["vokal","ADJ",[],"ADJ"]'


def accepted(span):
    if span["route"] == "MORPH" and span["admission"]["accepted"]:
        return span["accepted_path"]["key"]
    return None


def proof(left, middle, right, row):
    if accepted(left) != GERI or left["input_ids"] != [217299]:
        return None, "left_not_accepted_adj"
    key = accepted(right)
    if not key or not verb_use(json.loads(key)):
        return None, "right_not_accepted_yap"
    if not row["boundary"]["allowed"] or not row["search_complete"] or not row["encodable"]:
        return None, "ineligible_head"
    if NOUN not in row["candidate_keys"]:
        return None, "noun_missing_in_a1"
    if middle["route"] != "BPE" or middle["reason"] != "P21_LOW_PATH_CONFIDENCE":
        return None, "preserve_previous_admission"
    d = row["decision"]
    if not d or d["path"]["key"] not in {ADJECTIVE, NOUN}:
        return None, "other_analysis"
    return dict(left_start=left["start"], right_start=right["start"], right_key=key,
                left_ids=left["input_ids"], right_ids=right["input_ids"],
                prior_key=d["path"]["key"]), "frozen_neighbours"


class NounScorer:
    def __init__(self, parent):
        self.parent = parent.scorer
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = f"P249:{self.parent.model_id}:{parent.gate.model_id}:{digest(BASE / 'model.py')}"
        self.active = ContextVar("p249_vocal_noun", default=None)

    def score(self, words, index, keys):
        old = self.parent.score(words, index, keys)
        if self.active.get() != (words, index) or NOUN not in keys or ADJECTIVE not in keys:
            return old
        best = min(range(len(keys)), key=lambda k: (-old.total[k], keys[k]))
        if keys[best] != ADJECTIVE:
            return old
        noun = keys.index(NOUN)
        total, context = list(old.total), list(old.context)
        total[noun] = math.nextafter(total[best], math.inf)
        context[noun] = total[noun] - old.local[noun]
        return Scores(tuple(total), old.local, tuple(context))


class VocalGate:
    def __init__(self, frozen, weight):
        self.frozen = frozen
        # The base calibrated model precedes both offsets for geri.
        self.base = frozen.delegate.base
        self.weight = weight

    def decide(self, word, decision, done, can):
        if not decision or MARK not in decision:
            return self.frozen.decide(word, decision, done, can)
        if word != "vokal" or decision["path"]["key"] != NOUN:
            raise ValueError("P249 A2 yalnız yalın vokal/NOUN yoluna uygulanabilir")
        prior = self.base.decide(word, decision, done, can)
        if prior["risk_score"] is None:
            return prior
        score = shift(prior["risk_score"], self.weight)
        ok = prior["threshold"] is not None and score >= prior["threshold"]
        return dict(prior, base_score=prior["risk_score"], risk_score=score, accepted=ok,
                    reason="P249_VOCAL_NOUN_ACCEPT" if ok else "P249_VOCAL_NOUN_BELOW_THRESHOLD")


class VocalTokenizer(NominalTokenizer):
    def __init__(self, parent):
        self.parent, self.frozen_gate = parent, parent.gate
        self.analyzer, self.codec = parent.analyzer, parent.codec
        self.a1_contract_id = parent.a1_contract_id
        self.scorer = NounScorer(parent)
        self.ranker = checked_ranker(self.scorer)
        self.gate = None

    def noun_proposal(self, ctx, j, row):
        """Score a conditional noun proposal. Only prepare() can mark a live decision."""
        if row["decision"]["path"]["key"] == NOUN:
            return row["decision"]
        native = self.analyzer.candidates("vokal")
        if not native["search_complete"] or not any(
                p["key"] == NOUN and encodable(p, self.codec) for p in native["paths"]):
            return None
        unit = ctx.units[j]
        words = tuple(ctx.words(unit))
        active = self.scorer.active.set((words, unit.index))
        try:
            d = self.ranker.choose(words, unit.index, native["paths"], self.codec)
        finally:
            self.scorer.active.reset(active)
        if not d or d["path"]["key"] != NOUN or not encodable(d["path"], self.codec):
            raise ValueError("P249 A3 mevcut yalın isim yolunu seçemedi")
        return d

    def prepare(self, ctx):
        _, original, _ = self.parent.prepare(ctx)
        child, notes = original.copy(), {}
        before = None
        for i in range(len(ctx.units)):
            pair = window(ctx, i)
            if not pair:
                continue
            j, k = pair
            if before is None:
                _, before = emit(ctx, original, self.frozen_gate, self.codec)
            link, reason = proof(before[i], before[j], before[k], original[j])
            notes[j] = dict(link=link, reason=reason)
            if not link:
                continue
            d = self.noun_proposal(ctx, j, original[j])
            if d is None:
                notes[j]["reason"] = "noun_not_encodable"
                continue
            child[j] = dict(original[j], decision=dict(d, **{MARK: link}), encodable=True)
        return original, child, notes

    def bind(self, path):
        cfg = read(path)
        if (cfg["a1"], cfg["a3"], cfg["parent_a2"], cfg["threshold"], cfg["scope"]) != (
                self.a1_contract_id, self.scorer.model_id, self.frozen_gate.model_id,
                self.frozen_gate.delegate.base.model["threshold"], MARK):
            raise ValueError("P249 A1, A3, A2 veya eşik kimliği farklı")
        self.gate = BoundGate(VocalGate(self.frozen_gate, cfg["weight"]), scorer_id=cfg["a3"],
                              a1_contract_id=cfg["a1"], model_id="P249-A2:" + digest(path))
