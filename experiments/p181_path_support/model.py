"""Pilot under the a23 score-only contract."""
from functools import lru_cache
import math

from a23.runtime import BoundGate, P21Scorer, Scores, Tokenizer
from confidence_p21 import Gate as BaseGate
from experiments.p180_bulk_admission.model import Gate as ParentGate, probability
from experiments.p180_bulk_admission.run import read
from experiments.p181_path_support.audit import BASE, P180
from experiments.p181_path_support.support import neighbours
from stable_p21 import digest


class Scorer:
    def __init__(self, base, table):
        self.base, self.table = base, table
        self.a1_contract_id = base.a1_contract_id
        self.model_id = ":".join(("P181",base.model_id,digest(BASE/"model.py"),
                                  digest(BASE/"support.py"),digest(BASE/"train-support.json")))

    @lru_cache(maxsize=8192)
    def support(self, words, i):
        # Conflicting contextual testimony vetoes a surface-only intervention.
        known = [self.table[k] for k in neighbours(words,i) if k in self.table]
        if not known:
            known = [self.table.get(words[i],{})]
        keys = {key for row in known for key in row}
        if len(keys) != 1:
            return None, 0.
        key, = keys
        n = max(row[key] for row in known)
        return (key, min(math.log1p(n), math.log(11))) if n >= 3 else (None,0.)

    def score(self, words, index, keys):
        scores = self.base.score(words,index,keys)
        target, bonus = self.support(tuple(words),index)
        if target not in keys or keys[min(range(len(keys)),key=lambda j:(-scores.total[j],keys[j]))] == target:
            return scores
        j = keys.index(target)
        total, context = list(scores.total), list(scores.context)
        total[j] += bonus
        context[j] += bonus
        return Scores(tuple(total),scores.local,tuple(context))


def features(table, raw, key):
    row = table.get(raw,{})
    same = row.get(key,0.)
    return [math.log1p(same), math.log1p(max(0.,sum(row.values())-same))]


class Gate:
    def __init__(self, parent, table, model):
        self.parent, self.table, self.model = parent, table, model

    def decide(self, raw, decision, search_complete, can_encode):
        old = self.parent.decide(raw,decision,search_complete,can_encode)
        if old["risk_score"] is None or raw not in self.table:
            return old
        x = features(self.table,raw,decision["path"]["key"])
        p = probability(old["risk_score"],x,self.model["weights"])
        t = self.model["threshold"]
        accepted = t is not None and p >= t
        return dict(accepted=accepted,reason="P181_ACCEPT" if accepted else "P181_BPE",
                    risk_score=p,calibrated_probability=None,threshold=t)


def tokenizer():
    m = read(BASE/"gate.json")
    table = read(BASE/"train-support.json")["votes"]
    scorer = Scorer(P21Scorer(),table)
    if (scorer.model_id != m["scorer_id"] or scorer.a1_contract_id != m["a1_contract_id"]
            or digest(P180/"model.json") != m["parent"]):
        raise ValueError("P181 model kimliği değişmiş")
    delegate = Gate(ParentGate(BaseGate(),read(P180/"model.json")),table,m)
    gate = BoundGate(delegate,scorer_id=scorer.model_id,a1_contract_id=scorer.a1_contract_id,
                     model_id="P181:"+digest(BASE/"gate.json"))
    return Tokenizer(scorer,gate)
