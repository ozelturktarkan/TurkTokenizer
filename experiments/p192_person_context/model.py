"""P192 only reranks existing physical roots; P185 supplies all other decisions."""
from copy import copy
from pathlib import Path

from a23.runtime import BoundGate
from experiments.p185_plural_owner import model as p185
from experiments.p191_person_pair import model as pair
from experiments.p191_person_pair.model import bare, root_ids, title
from experiments.p192_person_context.syntax import attachment
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p192_person_context"
GROUPS = ("title/given", "title/surname", "action/given", "action/surname")


class Scorer(pair.Scorer):
    def __init__(self, parent):
        self.parent, self.provider, self.codec = parent.scorer, parent.analyzer, parent.codec
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = ":".join(("P192", parent.gate.model_id, self.parent.model_id,
                                  digest(BASE/"model.py"), digest(BASE/"syntax.py"), digest(pair.BASE/"model.py")))

    def witness(self, words, i):
        raw = words[i]
        if not title(raw):
            return None
        hits = []
        for j, role, k in ((i, "given", i+1), (i-1, "surname", i-1)):
            cue = attachment(words, j)
            if cue and self.proper_neighbor(words[k]):
                hits.append(dict(group=cue[0]+"/"+role, cue=cue[1], neighbor=words[k],
                                 common=bare(raw, "NOUN"), proper=bare(raw, "PROPN")))
        return hits[0] if len(hits) == 1 else None


class Ranker(pair.Ranker):
    def update(self, words, i, paths, codec, old):
        result = super().update(words, i, paths, codec, old)
        if result is not old:
            result[MARK] = result.pop(pair.MARK)
        return result


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, frozenset(enabled)

    def decide(self, raw, d, done, can):
        w = d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw, d, done, can)
        ok = (done and can and w["group"] in self.enabled and w["proper"] == d["path"]["key"] == bare(raw, "PROPN"))
        return dict(accepted=ok, reason="P192_PERSON_ACCEPT" if ok else "P192_PERSON_ABSTAIN",
                    risk_score=None, calibrated_probability=None)


def identity(parent, scorer):
    return dict(a1=parent.a1_contract_id, a3=scorer.model_id, parent_a3=parent.scorer.model_id,
                parent_a2=parent.gate.model_id, calibration=digest(BASE/"calibration.py"))


def bind(parent, scorer, file):
    cfg = pair.read(file)
    if (cfg["identity"] != identity(parent, scorer) or not set(cfg["enabled"]) <= set(GROUPS)
            or cfg["evidence"] != digest(file.with_name("calib.json"))):
        raise ValueError("P192 A2, A3 veya kalibrasyon kanıtı uyuşmuyor")
    child = copy(parent)
    child.scorer, child.ranker = scorer, Ranker(parent, scorer)
    child.gate = BoundGate(Gate(parent.gate, cfg["enabled"]), scorer_id=scorer.model_id,
                           a1_contract_id=parent.a1_contract_id, model_id="P192-A2:"+digest(file))
    return child


def tokenizer(directory):
    directory = Path(directory)
    receipt = pair.read(directory/"receipt.json")["outputs"]
    for name in ("gate.json", "calib.json"):
        if digest(directory/name) != receipt[name]:
            raise ValueError("P192 makbuzu uyuşmuyor " + name)
    parent = p185.tokenizer()
    return bind(parent, Scorer(parent), directory/"gate.json")
