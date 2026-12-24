"""Two-pass scoring. Both neighbours must have been emitted by the frozen parent."""
from contextvars import ContextVar
import math
from pathlib import Path

from a23.runtime import BoundGate, Scores, Tokenizer, checked_ranker
from candidates_p21 import encodable
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read
from experiments.p241_right_aorist import model as p241
from pipeline_p21 import emit, propose
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
P241_RUN = p241.BASE / "runs/20261212T001544889920Z"
MARK = "p242_dative_aorist"
FINITE = '["gel","VERB",[["TAM_AOR","-"],["AGR_3_SING","-"]],"VERB"]'
INCOME = '["gelir","NOUN",[],"NOUN"]'
DATIVES = {f'["{lemma}","NOUN",[["CASE_DAT","-"]],"NOUN"]' for lemma in ("görev", "iktidar")}
VERB_IDS = [216957, 224237, 223729]


def accepted_key(span):
    if span["route"] == "MORPH" and span["admission"]["accepted"]:
        return span["accepted_path"]["key"]


def link(ctx, i, j, before):
    if i < 2:
        return None
    prev, gap, current = ctx.units[i-2:i+1]
    sep = ctx.text[gap.start:gap.end]
    if (prev.kind != "WORD" or prev.group != current.group or prev.index + 1 != current.index
            or gap.kind != "LAYOUT" or not sep.isspace() or sep.splitlines() != [sep]):
        return None
    left, right = before[i], before[j]
    if (left["raw"], right["raw"]) != ("gelir", "gelmez"):
        return None
    dat, neg = accepted_key(before[i-2]), accepted_key(right)
    if dat in DATIVES and neg and p241.matching_paths(FINITE, neg):
        return dict(dative_key=dat, dative_ids=before[i-2]["input_ids"], right_key=neg,
                    right_ids=right["input_ids"], right_start=right["start"])


class LinkScorer:
    def __init__(self, parent, peer_gate_id):
        self.parent = parent
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = f"P242:{parent.model_id}:{peer_gate_id}:{digest(BASE / 'model.py')}"
        self.active = ContextVar("p242_observed_link", default=None)

    def score(self, words, index, keys):
        old = self.parent.score(words, index, keys)
        if self.active.get() != (words, index) or FINITE not in keys or INCOME not in keys:
            return old
        winner = min(range(len(keys)), key=lambda n: (-old.total[n], keys[n]))
        if keys[winner] != INCOME:
            return old
        # Give the observed verb path precedence without assigning it a confidence margin.
        v = keys.index(FINITE)
        total, context = list(old.total), list(old.context)
        total[v] = math.nextafter(total[winner], math.inf)
        context[v] = total[v] - old.local[v]
        return Scores(tuple(total), old.local, tuple(context))


def with_gate_evidence(decision, right, attachment=None):
    ev = decision["context_evidence"]
    features = dict(ev["features"], ev_p242_right_accepted=1.)
    updated = dict(decision, context_evidence=dict(ev, features=features))
    updated[p241.MARK] = right
    if attachment:
        features["ev_p242_dative_link"] = 1.
        updated[MARK] = attachment
    return updated


class ScopedGate:
    def __init__(self, base, fitted):
        self.base, self.fitted = base, fitted

    def decide(self, raw, decision, done, can):
        if not decision or not decision.get(MARK):
            return self.base.decide(raw, decision, done, can)
        return self.fitted.decide(raw, decision, done, can)


class DativeTokenizer(Tokenizer):
    def __init__(self, parent):
        self.parent = parent
        self.codec, self.analyzer = parent.codec, parent.analyzer
        self.a1_contract_id = parent.a1_contract_id
        self.scorer = LinkScorer(parent.scorer, parent.original_gate.model_id)
        self.ranker = checked_ranker(self.scorer)
        self.gate = None

    def prepare(self, ctx):
        original = propose(ctx, self.parent.ranker, self.analyzer, self.codec)
        child = original.copy()
        pairs = list(p241.surface_pairs(ctx))
        if not pairs:
            return original, child
        _, before = emit(ctx, original, self.parent.original_gate, self.codec)
        for i, j in pairs:
            item = original[i]
            proof = p241.witness(before[i], before[j])
            if proof:
                d = item["decision"]
                original[i] = dict(item, decision=dict(d, **{p241.MARK: proof}))
                child[i] = dict(item, decision=with_gate_evidence(d, proof))
            attachment = link(ctx, i, j, before)
            if not (attachment and item["search_complete"] and item["boundary"]["allowed"]
                    and item["decision"] and item["decision"]["path"]["key"] == INCOME):
                continue
            native = self.analyzer.candidates(before[i]["raw"])
            if not any(p["key"] == FINITE and encodable(p, self.codec) for p in native["paths"]):
                continue
            u = ctx.units[i]
            words = tuple(ctx.words(u))
            token = self.scorer.active.set((words, u.index))
            try:
                decision = self.ranker.choose(words, u.index, native["paths"], self.codec)
            finally:
                self.scorer.active.reset(token)
            if decision["path"]["key"] != FINITE or not encodable(decision["path"], self.codec):
                raise ValueError("P242 A3 sırası ile fiziksel fiil yolu uyuşmuyor")
            right = dict(left_key=FINITE, right_score=before[j]["admission"]["risk_score"], **attachment)
            child[i] = dict(item, decision=with_gate_evidence(decision, right, attachment), encodable=True)
        return original, child

    def bind(self, path):
        cfg = read(path)
        if (cfg["a1"], cfg["a3"], cfg["parent_gate"]) != (
                self.a1_contract_id, self.scorer.model_id, self.parent.gate.model_id):
            raise ValueError("P242 A2 bileşen kimliği uyuşmuyor")
        fitted = p241.parent.previous.RefittedGate(cfg, self.parent.original_gate.delegate.frequencies)
        self.gate = BoundGate(ScopedGate(self.parent.gate, fitted), scorer_id=self.scorer.model_id,
                              a1_contract_id=self.a1_contract_id, model_id="P242-A2:" + digest(path))

    def compare(self, text):
        if self.gate is None:
            raise ValueError("P242 A2 henüz kalibre edilmedi")
        ctx = prepare_text(text)
        original, child = self.prepare(ctx)
        _, before = emit(ctx, original, self.parent.gate, self.codec)
        ids, after = emit(ctx, child, self.gate, self.codec)
        return before, dict(raw=text, input_ids=ids, spans=after, layers=dict(
            a1=self.a1_contract_id, a3=self.scorer.model_id, a2=self.gate.model_id),
            tokenizer_version="A23-EXPERIMENT-1", release_channel="experiment",
            production_selected=False, lossless=True)

    def analyze_sentence(self, text):
        return self.compare(text)[1]
