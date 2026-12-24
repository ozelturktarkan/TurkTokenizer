"""Dispatch complete, frozen A3/A2 pairs at individual word positions."""
import json
from pathlib import Path

from a23.runtime import BoundGate, Tokenizer
from context_p21 import prepare_text
from experiments.p241_right_aorist import model as pair
from experiments.p242_dative_aorist import model as dative
from experiments.p244_comma_boundary.model import comma_offsets
from experiments.p245_geri_nominal.model import surface
from experiments.p246_vocal_witnesses.pilot import applies
from experiments.p247_vocal_yap import model as direct
from experiments.p248_vocal_candidate import model as alternative
from experiments.p249_vocal_noun import model as vocal
from pipeline_p21 import emit, propose
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
ROUTER = "P251:" + digest(Path(__file__))


def may_route(ctx):
    """A necessary condition, also used for exact reuse of frozen P185 records."""
    return (any(u.kind == "WORD" and surface(ctx, i) == "geri" for i, u in enumerate(ctx.units))
            or bool(comma_offsets(ctx)) or any(pair.surface_pairs(ctx)))


def simple_yap(key):
    return direct.verb_use(key) and all(tag != "VOICE_CAUS" for tag, _ in key[2])


def select(ctx, base, candidate):
    """Only observable proposal evidence. No labels, archived outcomes or score thresholds."""
    owners, blocked = {}, {}
    at = {u.start:i for i, u in enumerate(ctx.units)}

    def assign(i, reason):
        if i not in base or i not in candidate:
            raise ValueError("P251 bağ kanıtı sözcük dışında")
        owners.setdefault(i, []).append(reason)

    commas = set(comma_offsets(ctx))
    for i, row in candidate.items():
        u = ctx.units[i]
        original = base[i]
        if (row["candidate_keys"] != original["candidate_keys"]
                or row["search_complete"] != original["search_complete"]):
            raise ValueError("P251 kollarının A1 adayları farklı")
        before = original["boundary"]
        if (not before["allowed"] and row["boundary"]["allowed"]
                and before["reason"] == "P20_UNRESOLVED_ORTHOGRAPHIC_GROUP"
                and (u.end in commas or u.start-1 in commas)):
            assign(i, "P244_comma")
        d = row["decision"]
        if not d:
            continue
        raw = ctx.text[u.start:u.end]
        if pair.MARK in d:
            proof = d[pair.MARK]
            j = at[proof["right_start"]]
            if not pair.matching_paths(d["path"]["key"], proof["right_key"]):
                raise ValueError("P251 geniş zaman bağında yol uyuşmuyor")
            reason = "P243_dative" if dative.MARK in d else "P241_pair"
            assign(i, reason)
            assign(j, reason)
            if dative.MARK in d:
                assign(i-2, reason)
        if vocal.MARK in d:
            link = d[vocal.MARK]
            verb = json.loads(link["right_key"])
            if simple_yap(verb):
                for member in (at[link["left_start"]], i, at[link["right_start"]]):
                    assign(member, "P249_triple")
            else:
                blocked[i] = verb
        elif direct.MARK in d or alternative.MARK in d:
            mark = direct.MARK if direct.MARK in d else alternative.MARK
            verb = d[mark]["verb_key"]
            if simple_yap(verb):
                assign(i, "P247_direct" if mark == direct.MARK else "P248_alternative")
            else:
                blocked[i] = verb
        elif applies(raw, d):
            assign(i, "P246_vocal")
    # A coincident comma must not reactivate a rejected direct vocal link.
    for i in blocked:
        owners.pop(i, None)
    return owners, blocked


class PairGate:
    """Resolve ownership fixed before emission, forwarding the unmodified A3 decision."""
    def __init__(self, default, specialist, proposals, owners):
        self.default = default
        self.specialist = specialist
        self.selected = {id(proposals[i]["decision"]) for i in owners if proposals[i]["decision"] is not None}
        if any(i not in owners and id(p["decision"]) in self.selected for i, p in proposals.items()):
            raise ValueError("P251 paylaşılan karar nesnesi")

    def decide(self, raw, decision, done, can):
        gate = self.specialist if id(decision) in self.selected else self.default
        return gate.decide(raw, decision, done, can)


class ScopedTokenizer(Tokenizer):
    """Both scorers and both gates keep their own original contracts and identities."""
    def __init__(self, default, specialist):
        if default.a1_contract_id != specialist.a1_contract_id:
            raise ValueError("P251 A1 kimlikleri farklı")
        self.default, self.specialist = default, specialist
        self.a1_contract_id = default.a1_contract_id
        self.codec, self.analyzer = default.codec, default.analyzer
        self.layers = {"a1": self.a1_contract_id, "router": ROUTER}
        for key, model in (("P185", default), ("P249", specialist)):
            if (not isinstance(model.gate, BoundGate) or model.gate.scorer_id != model.scorer.model_id
                    or model.gate.a1_contract_id != self.a1_contract_id):
                raise ValueError("P251 A3 ve A2 eşleşmiyor")
            self.layers[key] = dict(a3=model.scorer.model_id, a2=model.gate.model_id)

    def prepare(self, ctx):
        base = propose(ctx, self.default.ranker, self.analyzer, self.codec)
        if not may_route(ctx):
            return base, None, {}, {}
        _, rows, _ = self.specialist.prepare(ctx)
        if rows.keys() != base.keys():
            raise ValueError("P251 birim sınırları farklı")
        owners, blocked = select(ctx, base, rows)
        return base, rows, owners, blocked

    def emit_selected(self, ctx, base, rows, owners):
        if not owners:
            return emit(ctx, base, self.default.gate, self.codec)
        combined = {i:rows[i] if i in owners else p for i,p in base.items()}
        gate = PairGate(self.default.gate, self.specialist.gate, combined, owners)
        return emit(ctx, combined, gate, self.codec)

    def analyze_sentence(self, text):
        ctx = prepare_text(text)
        base, rows, owners, blocked = self.prepare(ctx)
        ids, spans = self.emit_selected(ctx, base, rows, owners)
        return dict(raw=text, input_ids=ids, spans=spans, layers=self.layers,
                    routed={ctx.units[i].start:why for i,why in owners.items()},
                    blocked={ctx.units[i].start:key for i,key in blocked.items()},
                    production_selected=False, release_channel="experiment",
                    tokenizer_version="A23-EXPERIMENT-1", lossless=True)
