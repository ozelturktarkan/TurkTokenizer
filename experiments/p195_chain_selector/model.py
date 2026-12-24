"""Context reranking of physical suffix rivals over the frozen P185 proposal."""
from copy import copy
from functools import lru_cache
import json
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable, encode_path
from experiments.p193_structural import model as structural
from experiments.p193_structural.model import Inventory, features, logit, parse, proper, read, scope
from experiments.p185_plural_owner import model as p185
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
TRAIN_TABLE = structural.BASE / "runs/20261205T065734834813Z/structure.json"
MARK = "p195_chain_selector"
CHANNELS = ("keep", "switch")


def physical_paths(raw, paths, codec):
    # Match P21's preferred executable realization when one key has several paths.
    selected = {}
    for p in paths:
        if not encodable(p, codec):
            continue
        order = json.dumps(p["parts"], sort_keys=True, ensure_ascii=False)
        if p["key"] not in selected or order > selected[p["key"]][0]:
            selected[p["key"]] = order, p
    return {k: tuple(encode_path(p, codec, raw)) for k, (_, p) in selected.items()
            if p["parts"] and p["parts"][0]["kind"] == "ROOT"}


def rivals(anchor, physical):
    ids = physical.get(anchor)
    if not ids:
        return set()
    root, pos, events, _ = parse(anchor)
    return {k for k, other in physical.items() if ids[0] == other[0] and ids != other
            and parse(k)[:2] == (root, pos) and parse(k)[2] != events}


class Scorer(structural.Scorer):
    def __init__(self, parent, inv, file=TRAIN_TABLE):
        super().__init__(parent, inv, file)
        self.codec = parent.codec
        self.model_id = "P195-A3:" + digest(BASE/"model.py") + ":" + self.model_id

    @lru_cache(maxsize=8192)
    def physical(self, raw):
        native = self.inv.provider.candidates(raw)
        if not native["search_complete"] or not scope(raw, native["paths"]):
            return {}
        return physical_paths(raw, native["paths"], self.codec)

    @lru_cache(maxsize=1)
    def baseline(self, words, index, keys):
        base = self.parent.score(words, index, keys)
        base.validate(len(keys))
        anchor = min(zip(keys, base.total), key=lambda pair: (-pair[1], pair[0]))[0]
        return base, anchor

    def score(self, words, index, keys):
        if not keys:
            return self.parent.score(words, index, keys)
        base, anchor = self.baseline(words, index, keys)
        choices = rivals(anchor, self.physical(words[index]))
        if not choices:
            return base
        bonuses = self.adjustments(words, index, keys)
        origin = bonuses[keys.index(anchor)]
        # A non-rival keeps its P185 score. The anchor is the common zero point.
        delta = tuple(max(0., b-origin) if k in choices else 0. for k,b in zip(keys, bonuses, strict=True))
        return Scores(tuple(v+d for v,d in zip(base.total, delta)), base.local,
                      tuple(v+d for v,d in zip(base.context, delta)))


class Ranker:
    def __init__(self, parent, scorer):
        self.parent, self.scorer = parent, scorer
        self.ranker = checked_ranker(scorer)

    def update(self, words, i, paths, codec, old, verdict, done):
        if not old or not done or verdict["accepted"] or verdict["reason"] != "P180_BPE":
            return old
        raw, anchor = words[i], old["path"]["key"]
        if not scope(raw, paths) or not encodable(old["path"], codec):
            return old
        physical = self.scorer.physical(raw)
        options = rivals(anchor, physical)
        if not options or tuple(encode_path(old["path"], codec, raw)) != physical[anchor]:
            return old
        keys = tuple(sorted({p["key"] for p in paths}))
        if self.scorer.baseline(tuple(words), i, keys)[1] != anchor:
            return old
        d = self.ranker.choose(words, i, paths, codec)
        k = d["path"]["key"]
        if k != anchor and k not in options:
            raise ValueError("A3 aynı kök ve ek zinciri kapsamı dışına çıktı")
        if tuple(encode_path(d["path"], codec, raw)) != physical[k]:
            raise ValueError("A3 fiziksel aday yolu uyuşmuyor")
        return dict(d, **{MARK: dict(channel="keep" if k == anchor else "switch", key=k, old_key=anchor,
                    old_ids=physical[anchor], ids=physical[k], rivals=len(options), a3=self.scorer.model_id,
                    x=features(d, verdict, k != anchor))})

    def choose(self, words, i, paths, codec):
        old = self.parent.ranker.choose(words, i, paths, codec)
        if not old or not scope(words[i], paths):
            return old
        done = self.parent.analyzer.candidates(words[i])["search_complete"]
        verdict = self.parent.gate.decide(words[i], old, done, encodable(old["path"], codec))
        return self.update(words, i, paths, codec, old, verdict, done)


class Gate:
    def __init__(self, parent, cfg):
        self.parent, self.cfg = parent, cfg

    def decide(self, raw, d, done, can):
        w = d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw, d, done, can)
        channel = "switch" if w["old_key"] != d["path"]["key"] else "keep"
        if (channel, d["path"]["key"], self.cfg["a3"]) != (w["channel"], w["key"], w["a3"]):
            raise ValueError("P195 A2 ve seçili zincir uyuşmuyor")
        rule = self.cfg["channels"][channel]
        ok = bool(done and can and rule["cut"] is not None and logit(w["x"], rule["weights"]) >= rule["cut"])
        return dict(accepted=ok, reason="P195_"+channel+("_ACCEPT" if ok else "_BPE"),
                    risk_score=None, calibrated_probability=None)


def identity(parent, scorer):
    return dict(a1=parent.a1_contract_id, a3=scorer.model_id, parent=parent.gate.model_id,
                fit_code=digest(BASE/"learn.py"))


def bind(parent, scorer, directory):
    file = directory/"gate.json"
    cfg = read(file)
    if any(cfg[k] != v for k,v in identity(parent, scorer).items()) or set(cfg["channels"]) != set(CHANNELS):
        raise ValueError("P195 kalibrasyon sözleşmesi uyuşmuyor")
    child = copy(parent)
    child.scorer, child.ranker = scorer, Ranker(parent, scorer)
    child.gate = BoundGate(Gate(parent.gate, cfg), a1_contract_id=parent.a1_contract_id,
                           scorer_id=scorer.model_id, model_id="P195-A2:"+digest(file))
    return child


def tokenizer(directory):
    directory = Path(directory)
    receipt = read(directory/"receipt.json")
    if digest(directory/"gate.json") != receipt["outputs"]["gate.json"]:
        raise ValueError("P195 kapı makbuzu değişti")
    parent = p185.tokenizer()
    return bind(parent, Scorer(parent, Inventory(parent.analyzer)), directory)
