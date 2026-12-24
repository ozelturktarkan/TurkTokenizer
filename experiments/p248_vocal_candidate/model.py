"""Score geri using an alternative head analysis, without rewriting either neighbour."""
from pathlib import Path

from a23.runtime import BoundGate
from candidates_p21 import encodable, encode_path
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist.model import shift
from experiments.p245_geri_nominal import model as nominal
from experiments.p247_vocal_yap.model import verb_use
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p248_vocal_candidate"
NOUN = '["vokal","NOUN",[],"NOUN"]'


def raw(ctx, i):
    u = ctx.units[i]
    return ctx.text[u.start:u.end]


def window(ctx, i):
    """Necessary surface condition shared by inference and calibration reuse."""
    if ctx.units[i].kind != "WORD" or raw(ctx, i) != "geri":
        return None
    j = nominal.near(ctx, i, 1)
    if j is None or raw(ctx, j) != "vokal":
        return None
    k = nominal.near(ctx, j, 1)
    if k is None or not raw(ctx, k).startswith("yap"):
        return None
    return j, k


def alternative(analyzer, codec, word, key):
    native = analyzer.candidates(word)
    if not native["search_complete"]:
        return None
    return next((p for p in native["paths"] if p["key"] == key and encodable(p, codec)), None)


def attachment(ctx, i, rows, prior, analyzer, codec):
    if prior != "no_surface_noun_head":
        return None, "outside_parent_scope"
    pair = window(ctx, i)
    if pair is None:
        return None, "no_adjacent_window"
    j, k = pair
    left = nominal.near(ctx, i, -1, word=False)
    if nominal.surface(ctx, left) in {"gerisin", "gerisi", "geri", "geriye", "ileri"}:
        return None, "directional_repetition"
    if nominal.observed(rows, i) != ["geri", "ADV", [], "ADV"]:
        return None, "ineligible_or_not_adv"
    winner = nominal.observed(rows, j)
    if not winner or nominal.noun(winner):
        return None, "head_ineligible_or_already_noun"
    verb = nominal.observed(rows, k)
    if not verb_use(verb):
        return None, "no_selected_yap_verb"
    if NOUN not in rows[j]["candidate_keys"]:
        return None, "noun_absent_in_a1"
    noun = alternative(analyzer, codec, "vokal", NOUN)
    if noun is None:
        return None, "noun_not_encodable_or_incomplete"
    return dict(head_start=ctx.units[j].start, selected_head=winner, alternative_key=NOUN,
                alternative_ids=encode_path(noun, codec, "vokal"), verb_start=ctx.units[k].start,
                verb_surface=raw(ctx, k), verb_key=verb), "alternative_noun"


class CandidateGate:
    def __init__(self, parent, weight):
        self.parent = parent
        # The calibrated logit before P247's witness term. Never add both offsets.
        self.base = parent.delegate.fitted
        self.weight = weight

    def decide(self, word, decision, done, can):
        if not decision or MARK not in decision:
            return self.parent.decide(word, decision, done, can)
        if word != "geri" or decision["path"]["key"] != nominal.ADJ:
            raise ValueError("P248 kapısı yanlış yola bağlandı")
        prior = self.base.decide(word, decision, done, can)
        if prior["risk_score"] is None:
            return prior
        score = shift(prior["risk_score"], self.weight)
        accepted = prior["threshold"] is not None and score >= prior["threshold"]
        return dict(prior, accepted=accepted, risk_score=score, base_score=prior["risk_score"],
                    reason="P248_CANDIDATE_ACCEPT" if accepted else "P248_CANDIDATE_BELOW_THRESHOLD")


class CandidateTokenizer(nominal.NominalTokenizer):
    def __init__(self, parent):
        super().__init__(parent, parent.gate)
        self.scorer.model_id = f"P248:{parent.scorer.model_id}:{digest(BASE / 'model.py')}"

    def prepare(self, ctx):
        _, original, old_notes = self.parent.prepare(ctx)
        child, notes = original.copy(), {}
        for i, old in old_notes.items():
            link, why = attachment(ctx, i, original, old["reason"], self.analyzer, self.codec)
            notes[i] = dict(reason=why, parent_reason=old["reason"], link=link)
            if not link:
                continue
            if alternative(self.analyzer, self.codec, "geri", nominal.ADJ) is None:
                notes[i]["reason"] = "no_encodable_geri_adj"
                continue
            u = ctx.units[i]
            words = tuple(ctx.words(u))
            paths = self.analyzer.candidates("geri")["paths"]
            token = self.scorer.active.set((words, u.index))
            try:
                d = self.ranker.choose(words, u.index, paths, self.codec)
            finally:
                self.scorer.active.reset(token)
            if not d or d["path"]["key"] != nominal.ADJ or not encodable(d["path"], self.codec):
                raise ValueError("P248 sıralaması mevcut geri/ADJ yolunu vermedi")
            d[MARK] = link
            child[i] = dict(original[i], decision=d, encodable=True)
        return original, child, notes

    def bind(self, path):
        cfg = read(path)
        if (cfg["a1"], cfg["a3"], cfg["parent_a2"], cfg["threshold"]) != (
                self.a1_contract_id, self.scorer.model_id, self.frozen_gate.model_id,
                self.frozen_gate.delegate.fitted.model["threshold"]):
            raise ValueError("P248 A1, A3, A2 veya eşik kimliği uyuşmuyor")
        self.gate = BoundGate(CandidateGate(self.frozen_gate, cfg["weight"]), scorer_id=cfg["a3"],
                              a1_contract_id=cfg["a1"], model_id="P248-A2:" + digest(path))
