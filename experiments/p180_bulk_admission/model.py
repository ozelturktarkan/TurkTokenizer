"""Document-supported reliability of P21 proposals. Only admission changes."""
import json
import math
from pathlib import Path

from a23.runtime import BoundGate, P21Scorer, Tokenizer
from confidence_p21 import Gate as BaseGate
from path_ranker_p21 import lower
from stable_p21 import digest

BASE = Path(__file__).resolve().parent


def evidence_keys(raw, decision):
    root, pos, chain, final = json.loads(decision["path"]["key"])
    shape = [pos, chain, final]
    keys = ([lower(raw), root, *shape], [root, pos], shape,
            [*shape, "one" if decision["candidate_paths"] == 1 else "many"])
    return [json.dumps(k, ensure_ascii=False, separators=(",", ":")) for k in keys]


def inputs(raw, decision, tables):
    return [t.get(k, 0.) for t,k in zip(tables,evidence_keys(raw,decision),strict=True)]


def probability(original, values, weights):
    p = max(1e-15, min(1.-1e-15, original))
    z = max(-12., min(12., math.log(p/(1.-p)))) + sum(x*w for x,w in zip(values,weights,strict=True))
    return 1./(1.+math.exp(-max(-60.,min(60.,z))))


class Gate:
    def __init__(self, base, model):
        self.base = base
        self.model = model

    def decide(self, raw, decision, search_complete, can_encode):
        old = self.base.decide(raw,decision,search_complete,can_encode)
        if old["risk_score"] is None:
            return old
        p = probability(old["risk_score"],inputs(raw,decision,self.model["tables"]),self.model["weights"])
        t = self.model["threshold"]
        accept = t is not None and p >= t
        return dict(accepted=accept, reason="P180_ACCEPT" if accept else "P180_BPE",
                    risk_score=p, calibrated_probability=None, threshold=t)


def tokenizer(directory=None):
    directory = Path(directory or BASE/"results")
    path = directory/"model.json"
    m = json.loads(path.read_text(encoding="utf8"))
    receipt = json.loads((directory/"receipt.json").read_text(encoding="utf8"))
    scorer = P21Scorer()
    base = BaseGate()
    if (digest(path) != receipt["outputs"]["model.json"] or m["code"] != digest(Path(__file__))
            or m["scorer_id"] != scorer.model_id or m["a1_contract_id"] != scorer.a1_contract_id
            or m["base_gate"] != digest(base.path)):
        raise ValueError("P180 model/kapı kimliği uyuşmuyor")
    gate = BoundGate(Gate(base,m),scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                     model_id="P180:"+digest(path))
    return Tokenizer(scorer,gate)
