"""P244 proposals provide observable neighbouring analyses. No reference enters this module."""
from contextvars import ContextVar
import json
import math
from pathlib import Path

from a23.runtime import BoundGate, Scores, Tokenizer, checked_ranker
from candidates_p21 import encodable
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read
from experiments.p239_aorist_labels.pilot import RefittedGate
from experiments.p244_comma_boundary import model as comma
from pipeline_p21 import emit
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
ADJ = '["geri","ADJ",[],"ADJ"]'
ADV = '["geri","ADV",[],"ADV"]'
MARK = "p245_nominal_attachment"


def near(ctx, i, step, *, word=True):
    """Walk one token, across horizontal spacing only and within a context group."""
    j = i + step
    if 0 <= j < len(ctx.units) and ctx.units[j].kind == "LAYOUT":
        gap = ctx.units[j]
        space = ctx.text[gap.start:gap.end]
        if not space.isspace() or space.splitlines() != [space]:
            return None
        j += step
    if 0 <= j < len(ctx.units):
        u = ctx.units[j]
        if u.group == ctx.units[i].group and (not word or u.kind == "WORD"):
            return j
    return None


def surface(ctx, i):
    if i is None:
        return ""
    u = ctx.units[i]
    return ctx.text[u.start:u.end].replace("İ", "i").replace("I", "ı").lower()


def observed(rows, i):
    p = rows.get(i)
    if p and p["decision"] and p["boundary"]["allowed"] and p["search_complete"] and p["encodable"]:
        return json.loads(p["decision"]["path"]["key"])
    return None


def noun(k):
    return k and k[1] == k[3] == "NOUN" and all(
        tag.startswith(("CASE_", "POSS_", "NUMBER_")) for tag, _ in k[2])


def attachment(ctx, i, rows):
    j = near(ctx, i, 1)
    determiner = surface(ctx, j) == "bir"
    if determiner:
        j = near(ctx, j, 1)
    head = observed(rows, j)
    if not noun(head):
        return None, "no_surface_noun_head"
    left = near(ctx, i, -1, word=False)
    prev = surface(ctx, left)
    if prev in {"gerisin", "gerisi", "geri", "geriye", "ileri"}:
        return None, "directional_repetition"
    following = near(ctx, j, 1, word=False)
    after = observed(rows, following)
    tail = {tag for tag, _ in head[2]}
    if ("CASE_DAT" in tail and after and after[1] == "VERB"
            and after[0] in {"dön", "git", "gel", "yürü", "koş", "çık", "gir"}):
        return None, "motion_complement"

    cues = []
    if determiner:
        cues.append("intervening_determiner")
    if prev in {"daha", "en", "çok"}:
        cues.append("degree_modifier")
    if surface(ctx, following) in {"için", "ise"}:
        cues.append("nominal_postposition_or_topic")
    if noun(after) and any(tag.startswith("POSS_") for tag, _ in after[2]):
        cues.append("possessed_compound_head")
    before_left = near(ctx, left, -1, word=False) if left is not None else None
    if prev in {",", "ve", "veya"} and noun(observed(rows, before_left)):
        cues.append("nominal_coordination")
    if prev.isdecimal() and surface(ctx, before_left) in {"ve", "veya"}:
        contrast = near(ctx, before_left, -1)
        if surface(ctx, contrast) == "ileri":
            cues.append("quantified_direction_contrast")
    possessor = observed(rows, left)
    if (noun(possessor) and any(tag == "CASE_GEN" for tag, _ in possessor[2])
            and any(tag.startswith("POSS_") for tag in tail)):
        cues.append("matching_possessive_construction")
    if not cues:
        return None, "noun_without_independent_cue"
    return dict(head_start=ctx.units[j].start, head_surface=ctx.text[ctx.units[j].start:ctx.units[j].end],
                head_key=head, cues=cues), "nominal_attachment"


class NominalScorer:
    def __init__(self, parent):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = f"P245:{parent.model_id}:{digest(Path(comma.__file__))}:{digest(BASE / 'model.py')}"
        self.active = ContextVar("p245_observed_nominal_head", default=None)

    def score(self, words, index, keys):
        old = self.parent.score(words, index, keys)
        if self.active.get() != (words, index) or ADJ not in keys or ADV not in keys:
            return old
        best = min(range(len(keys)), key=lambda k: (-old.total[k], keys[k]))
        if keys[best] != ADV:
            return old
        total, context = list(old.total), list(old.context)
        adj = keys.index(ADJ)
        total[adj] = math.nextafter(total[best], math.inf)
        context[adj] = total[adj] - old.local[adj]
        return Scores(tuple(total), old.local, tuple(context))


class ScopedGate:
    def __init__(self, frozen, fitted):
        self.frozen, self.fitted = frozen, fitted

    def decide(self, raw, decision, done, can):
        gate = self.fitted if decision and MARK in decision else self.frozen
        return gate.decide(raw, decision, done, can)


class NominalTokenizer(Tokenizer):
    def __init__(self, parent, frozen_gate):
        self.parent, self.frozen_gate = parent, frozen_gate
        self.codec, self.analyzer = parent.codec, parent.analyzer
        self.a1_contract_id = parent.a1_contract_id
        self.scorer = NominalScorer(parent.scorer)
        self.ranker = checked_ranker(self.scorer)
        self.gate = None

    def prepare(self, ctx):
        original = comma.proposals(self.parent, ctx, comma.comma_offsets(ctx))
        child, diagnostics = original.copy(), {}
        for i, p in original.items():
            if surface(ctx, i) != "geri" or ctx.units[i].kind != "WORD":
                continue
            link, reason = attachment(ctx, i, original)
            diagnostics[i] = dict(link=link, reason=reason)
            if not link or not p["search_complete"] or not p["boundary"]["allowed"] or not p["decision"]:
                continue
            if p["decision"]["path"]["key"] != ADV:
                continue
            u = ctx.units[i]
            native = self.analyzer.candidates(ctx.text[u.start:u.end])
            if not any(path["key"] == ADJ and encodable(path, self.codec) for path in native["paths"]):
                continue
            words = tuple(ctx.words(u))
            token = self.scorer.active.set((words, u.index))
            try:
                decision = self.ranker.choose(words, u.index, native["paths"], self.codec)
            finally:
                self.scorer.active.reset(token)
            if decision["path"]["key"] != ADJ or not encodable(decision["path"], self.codec):
                raise ValueError("P245 gözlenen bağı mevcut sıfat yoluna uygulayamadı")
            ev = decision["context_evidence"]
            features = dict(ev["features"], ev_p245_nominal_attachment=1.)
            decision.update({MARK: link, "context_evidence": dict(ev, features=features)})
            child[i] = dict(p, decision=decision, encodable=True)
        return original, child, diagnostics

    def bind(self, path):
        cfg = read(path)
        if (cfg["a1"], cfg["a3"], cfg["parent_a2"]) != (
                self.a1_contract_id, self.scorer.model_id, self.frozen_gate.model_id):
            raise ValueError("A2 makbuzu P245 seçicisine ait değil")
        fitted = RefittedGate(cfg, self.parent.parent.original_gate.delegate.frequencies)
        self.gate = BoundGate(ScopedGate(self.frozen_gate, fitted), scorer_id=self.scorer.model_id,
                              a1_contract_id=self.a1_contract_id, model_id="P245-A2:" + digest(path))

    def analyze_sentence(self, text):
        ctx = prepare_text(text)
        _, rows, _ = self.prepare(ctx)
        ids, spans = emit(ctx, rows, self.gate, self.codec)
        return dict(raw=text, input_ids=ids, spans=spans, layers=dict(a1=self.a1_contract_id,
                    a3=self.scorer.model_id, a2=self.gate.model_id), production_selected=False,
                    release_channel="experiment", tokenizer_version="A23-EXPERIMENT-1", lossless=True)
