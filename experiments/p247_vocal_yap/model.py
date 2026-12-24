"""A local A3 feature derived only from the frozen proposals on the original text."""
from pathlib import Path

from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p198_input_lm.data import read
from experiments.p239_aorist_labels.pilot import RefittedGate
from experiments.p241_right_aorist.model import shift
from experiments.p245_geri_nominal import model as nominal
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p247_vocal_yap"


def verb_use(key):
    if not key or key[:2] != ["yap", "VERB"]:
        return False
    tags = [tag for tag, _ in key[2]]
    if any(t.startswith("DERIV_") for t in tags):
        return False
    return key[3] == "VERB" or any(t.startswith(("VN_", "CONV_", "PART_", "INF_")) for t in tags)


def attachment(ctx, i, rows, prior_reason):
    if prior_reason != "noun_without_independent_cue":
        return None, prior_reason
    j = nominal.near(ctx, i, 1)
    head = nominal.observed(rows, j)
    if nominal.surface(ctx, j) != "vokal" or head != ["vokal", "NOUN", [], "NOUN"]:
        return None, "no_bare_vocal_noun"
    k = nominal.near(ctx, j, 1)
    verb = nominal.observed(rows, k)
    if not verb_use(verb):
        return None, "no_adjacent_yap_verb"
    return dict(head_start=ctx.units[j].start, head_surface=nominal.surface(ctx, j), head_key=head,
                verb_start=ctx.units[k].start, verb_surface=nominal.surface(ctx, k), verb_key=verb,
                cues=["adjacent_vocal_yap"]), "attached"


class VocalYapGate:
    def __init__(self, parent, fitted, weight):
        self.parent, self.fitted, self.weight = parent, fitted, weight

    def decide(self, raw, decision, done, can):
        if not decision or MARK not in decision:
            return self.parent.decide(raw, decision, done, can)
        prior = self.fitted.decide(raw, decision, done, can)
        if prior["risk_score"] is None:
            return prior
        score = shift(prior["risk_score"], self.weight)
        threshold = prior["threshold"]
        accepted = threshold is not None and score >= threshold
        return dict(prior, accepted=accepted, risk_score=score, base_score=prior["risk_score"],
                    reason="P247_VOCAL_YAP_ACCEPT" if accepted else "P247_VOCAL_YAP_BELOW_THRESHOLD")


class VocalYapTokenizer(nominal.NominalTokenizer):
    def __init__(self, parent):
        super().__init__(parent, parent.gate)
        self.scorer.model_id = f"P247:{parent.scorer.model_id}:{digest(BASE / 'model.py')}"
        self.frequencies = parent.parent.parent.original_gate.delegate.frequencies

    def prepare(self, ctx):
        _, original, prior_notes = self.parent.prepare(ctx)
        child, notes = original.copy(), {}
        for i, note in prior_notes.items():
            p = original[i]
            link, reason = attachment(ctx, i, original, note["reason"])
            notes[i] = dict(link=link, reason=reason, parent_reason=note["reason"])
            if not link:
                continue
            if (not p["boundary"]["allowed"] or not p["search_complete"] or not p["encodable"]
                    or not p["decision"] or p["decision"]["path"]["key"] != nominal.ADV):
                notes[i]["reason"] = "ineligible_or_parent_not_adv"
                continue
            u = ctx.units[i]
            raw = ctx.text[u.start:u.end]
            if raw != "geri":
                notes[i]["reason"] = "outside_surface_scope"
                continue
            native = self.analyzer.candidates(raw)
            if not any(t["key"] == nominal.ADJ and encodable(t, self.codec) for t in native["paths"]):
                notes[i]["reason"] = "no_encodable_adj"
                continue
            words = tuple(ctx.words(u))
            active = self.scorer.active.set((words, u.index))
            try:
                d = self.ranker.choose(words, u.index, native["paths"], self.codec)
            finally:
                self.scorer.active.reset(active)
            if d["path"]["key"] != nominal.ADJ or not encodable(d["path"], self.codec):
                raise ValueError("P247 kanonik geri/ADJ yolunu puanlayamadı")
            ev = d["context_evidence"]
            features = dict(ev["features"], ev_p245_nominal_attachment=1., ev_p247_vocal_yap=1.)
            d.update({nominal.MARK: link, MARK: link, "context_evidence": dict(ev, features=features)})
            child[i] = dict(p, decision=d, encodable=True)
        return original, child, notes

    def bind(self, path):
        cfg = read(path)
        if (cfg["a1"], cfg["a3"], cfg["parent_a2"]) != (
                self.a1_contract_id, self.scorer.model_id, self.frozen_gate.model_id):
            raise ValueError("P247 A1/A3/A2 kimlikleri uyuşmuyor")
        fitted = RefittedGate(cfg, self.frequencies)
        self.gate = BoundGate(VocalYapGate(self.frozen_gate, fitted, cfg["witness_weight"]),
                              scorer_id=cfg["a3"], a1_contract_id=cfg["a1"], model_id="P247-A2:" + digest(path))
