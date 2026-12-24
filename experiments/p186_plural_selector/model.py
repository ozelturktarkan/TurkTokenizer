"""Promote an existing full plural-possessor path with the frozen P185 attachment evidence."""
from copy import copy
from functools import lru_cache
from math import inf, nextafter
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from experiments.p176_poss_acc_refit.model import parse, target_id
from experiments.p180_bulk_admission.run import read
from experiments.p182_object_scope.model import pair
from experiments.p185_plural_owner import model as p185
from stable_p21 import digest


BASE = Path(__file__).resolve().parent
PARENT = p185.BASE/"runs/20261201T144819024492Z"
MARK = "p186_changed_plural_path"
GROUPS = ("pronoun", "nominal")


def in_window(words, i):
    # A necessary condition shared with the evaluator. No document or target IDs.
    form = p185.p184.form
    return (i >= 2 and form(words[i]).endswith(("ları", "leri")) and
            any(form(w).endswith(("ların", "lerin")) for w in words[max(0, i-3):i-1]))


class Scorer:
    def __init__(self, parent):
        self.parent = parent.scorer
        self.attachment = parent.ranker.evidence
        self.compound = parent.ranker.parent.evidence
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P186:"+digest(BASE/"model.py")+":"+parent.gate.model_id+":"+self.parent.model_id

    @lru_cache(maxsize=512)
    def witness(self, words, i, key):
        rival = p185.plural_alternative(key)
        if rival is None or not in_window(words, i):
            return None
        if self.compound.channel(words, i, parse(key)[0]) != "linked_pair":
            return None
        phrase = self.attachment.phrase(words, i)
        if not phrase:
            return None
        raw = words[i]
        ids = self.attachment.obs.ids(raw, (key, rival))
        if ids and self.attachment.obs.ids(raw, pair(key)):
            return dict(phrase, key=key, singular_id=ids[0], rival=rival, plural_id=ids[1])
        return None

    def score(self, words, index, keys):
        before = self.parent.score(words, index, keys)
        if not keys or not in_window(words, index):
            return before
        winner = min(range(len(keys)), key=lambda j:(-before.total[j], keys[j]))
        w = self.witness(tuple(words), index, keys[winner])
        if not w or w["rival"] not in keys:
            return before
        j = keys.index(w["rival"])
        total, ctx = list(before.total), list(before.context)
        # Change order without manufacturing a confidence margin for A2.
        peak = nextafter(total[winner], inf)
        ctx[j] += peak-total[j]
        total[j] = peak
        return Scores(tuple(total), before.local, tuple(ctx))


class Ranker:
    def __init__(self, parent, scorer):
        self.parent, self.scorer = parent, scorer
        self.ranker = checked_ranker(scorer)

    def update(self, words, i, paths, codec, old):
        w = old.get(p185.MARK) if old else None
        if not w or not in_window(words, i):
            return old
        key = old["path"]["key"]
        if self.scorer.witness(tuple(words), i, key) != w:
            raise ValueError("P185 bağ tanığı ve P186 A3 kanıtı ayrıştı")
        new = self.ranker.choose(words, i, paths, codec)
        if new["path"]["key"] != w["rival"] or target_id(new["path"], codec, words[i]) != w["plural_id"]:
            raise ValueError("P186 A3 fiziksel çoğul sahip yolunu seçemedi")
        return dict(new, **{MARK: dict(w)})

    def choose(self, words, i, paths, codec):
        return self.update(words, i, paths, codec, self.parent.choose(words, i, paths, codec))


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, frozenset(enabled)

    def decide(self, raw, d, done, can):
        w = d.get(MARK) if d else None
        if w is None:
            return self.parent.decide(raw, d, done, can)
        accepted = w["rival"] == d["path"]["key"] and w["owner_type"] in self.enabled
        return dict(accepted=accepted, reason="P186_CALIB_ACCEPT" if accepted else "P186_CALIB_ABSTAIN",
                    risk_score=None, calibrated_probability=None)


def identity(parent, scorer):
    return dict(scorer_id=scorer.model_id, a1=scorer.a1_contract_id, parent_a3=parent.scorer.model_id,
                parent_gate=parent.gate.model_id, calibration_code=digest(BASE/"calibration.py"))


def bind(parent, scorer, path):
    cfg = read(path)
    if cfg["identity"] != identity(parent, scorer) or not set(cfg["enabled"]).issubset(GROUPS):
        raise ValueError("P186 A2/A3 eşleşmesi geçersiz")
    result = copy(parent)
    result.scorer = scorer
    result.ranker = Ranker(parent.ranker, scorer)
    result.gate = BoundGate(Gate(parent.gate.delegate, cfg["enabled"]), scorer_id=scorer.model_id,
                            a1_contract_id=scorer.a1_contract_id, model_id="P186-A2:"+digest(path))
    return result


def tokenizer(directory):
    directory = Path(directory)
    gate_path = directory/"gate.json"
    if digest(gate_path) != read(directory/"receipt.json")["outputs"]["gate.json"]:
        raise ValueError("Tamamlanan P186 kapısı makbuzla uyuşmuyor")
    parent = p185.tokenizer()
    return bind(parent, Scorer(parent), gate_path)
