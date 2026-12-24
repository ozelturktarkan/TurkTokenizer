"""A single A2 feature. Always obtain the peer's physical decision from frozen P240."""
import json
import math
from pathlib import Path

from a23.runtime import BoundGate, Tokenizer
from context_p21 import prepare_text
from experiments.p198_input_lm.data import read
from experiments.p240_aorist_witnesses import pilot as parent
from pipeline_p21 import emit, propose
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
P240 = parent.BASE / "runs/20261211T225612632209Z"
MARK = "p241_accepted_negative_aorist"


def load_parent():
    base = parent.tokenizer()
    rt = parent.previous.refitted(base, P240)
    rt.scorer.model_id = ":".join(("P240", base.scorer.model_id, digest(P240 / "weights.npy")))
    g = read(P240 / "gate.json")
    result = read(P240 / "result.json")
    assert rt.a1_contract_id == g["a1"] == result["a1"] and rt.scorer.model_id == g["a3"] == result["a3"]
    freq, _ = parent.frequencies(read(P240 / "label-edits.json"), read(P240 / "witnesses.json"))
    rt.gate = BoundGate(parent.previous.RefittedGate(g, freq), scorer_id=g["a3"], a1_contract_id=g["a1"],
                        model_id="P240-A2:" + digest(P240 / "gate.json"))
    assert rt.gate.model_id == result["a2"]
    return rt


def surface_pairs(ctx):
    for i in range(len(ctx.units) - 2):
        left, gap, right = ctx.units[i:i+3]
        if (left.kind != "WORD" or right.kind != "WORD" or gap.kind != "LAYOUT"
                or left.group != right.group or right.index != left.index + 1):
            continue
        separator = ctx.text[gap.start:gap.end]
        if not separator.isspace() or separator.splitlines() != [separator]:
            continue
        a = ctx.text[left.start:left.end].replace("İ", "i").lower()
        b = ctx.text[right.start:right.end].replace("İ", "i").lower()
        if a.isalpha() and b.isalpha() and a.endswith("r") and b.endswith(("maz", "mez")):
            yield i, i+2


def matching_paths(left, right):
    root, pos, chain, end = json.loads(left)
    tail = [["TAM_AOR", "-"], ["AGR_3_SING", "-"]]
    negative = ["POLARITY_NEG", "-"]
    return (pos == end == "VERB" and chain[-2:] == tail and negative not in chain
            and json.loads(right) == [root, pos, chain[:-2] + [negative] + tail, end])


def witness(left, right):
    # A numeric left score means all original search, encoding, name and boundary checks passed.
    if (not left["admission"] or left["admission"]["risk_score"] is None
            or right["route"] != "MORPH" or not right["admission"]["accepted"]):
        return None
    left_key = left["proposal"]["path"]["key"]
    right_key = right["accepted_path"]["key"]
    if matching_paths(left_key, right_key):
        return dict(left_key=left_key, right_key=right_key, right_start=right["start"],
                    right_ids=right["input_ids"], right_score=right["admission"]["risk_score"])
    return None


def shift(score, weight):
    if score in (0., 1.) or weight == 0.:
        return score
    z = math.log(score) - math.log1p(-score) + weight
    if z < 0:
        e = math.exp(z)
        return e / (1 + e)
    return 1 / (1 + math.exp(-z))


class Gate:
    def __init__(self, original, weight):
        self.original = original
        self.weight = weight

    def decide(self, raw, decision, done, can):
        old = self.original.decide(raw, decision, done, can)
        w = decision.get(MARK) if decision else None
        if not w or old["risk_score"] is None or w["left_key"] != decision["path"]["key"]:
            return old
        score = shift(old["risk_score"], self.weight)
        cut = old.get("threshold")
        accepted = cut is not None and score >= cut
        return dict(old, risk_score=score, accepted=accepted,
                    reason="P241_PAIR_ACCEPT" if accepted else "P241_PAIR_BELOW_THRESHOLD")


class PairTokenizer(Tokenizer):
    def __init__(self, original, gate_path):
        cfg = read(gate_path)
        self.a1_contract_id = original.a1_contract_id
        self.codec, self.analyzer = original.codec, original.analyzer
        self.ranker, self.scorer = original.ranker, original.scorer
        self.original_gate = original.gate
        assert (cfg["a1"], cfg["a3"], cfg["parent_a2"]) == (
            self.a1_contract_id, self.scorer.model_id, self.original_gate.model_id)
        self.gate = BoundGate(Gate(self.original_gate, cfg["weight"]), scorer_id=cfg["a3"],
                              a1_contract_id=cfg["a1"], model_id="P241-A2:" + digest(gate_path))

    def compare(self, text):
        ctx = prepare_text(text)
        proposals = propose(ctx, self.ranker, self.analyzer, self.codec)
        _, before = emit(ctx, proposals, self.original_gate, self.codec)
        for i, j in surface_pairs(ctx):
            w = witness(before[i], before[j])
            if w is not None:
                proposals[i] = dict(proposals[i], decision=dict(proposals[i]["decision"], **{MARK: w}))
        ids, after = emit(ctx, proposals, self.gate, self.codec)
        return before, dict(raw=text, input_ids=ids, spans=after, layers=dict(
            a1=self.a1_contract_id, a3=self.scorer.model_id, a2=self.gate.model_id),
            tokenizer_version="A23-EXPERIMENT-1", production_selected=False, release_channel="experiment", lossless=True)

    def analyze_sentence(self, text):
        return self.compare(text)[1]
