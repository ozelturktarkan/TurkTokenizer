"""Score only competing, encodable, bare roots in an adjacent personal-name pair."""
from copy import copy
from functools import lru_cache
import json
from math import inf, nextafter
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable, encode_path
from experiments.p176_poss_acc_refit.model import parse
from experiments.p180_bulk_admission.run import read
from experiments.p185_plural_owner import model as p185
from path_ranker_p21 import lower
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
GIVEN = ROOT / "upstream/base/data/person-names.dict"
LEXICON = ROOT / "upstream/base/data/lexicon-combined.dict"
MARK = "p191_person_pair"
GROUPS = ("given", "surname")


def title(s):
    return s.isalpha() and len(s) > 1 and s.istitle()


def entries(path):
    with path.open(encoding="utf8") as stream:
        return {name for line in stream if (fields := line.split()) and title(name := fields[0])}


@lru_cache(maxsize=8192)
def bare(raw, pos):
    return json.dumps([lower(raw), pos, [], pos], ensure_ascii=False, separators=(",", ":"))


def surname_form(raw):
    parts = raw.replace("’", "'").split("'")
    if len(parts) == 1 or (len(parts) == 2 and parts[1].isalpha() and parts[1].islower()):
        if title(parts[0]):
            return parts[0]
    return None


class Scorer:
    def __init__(self, parent, table):
        self.parent = parent.scorer
        self.provider, self.codec = parent.analyzer, parent.codec
        self.given = entries(GIVEN) | set(read(table)["given"])
        self.registered = entries(LEXICON)
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = ":".join(("P191", parent.gate.model_id, self.parent.model_id, digest(BASE/"model.py"),
                                  digest(table), digest(GIVEN), digest(LEXICON)))

    @lru_cache(maxsize=8192)
    def proper_neighbor(self, raw):
        stem = surname_form(raw)
        if not stem:
            return False
        native = self.provider.candidates(raw)
        if not native["search_complete"]:
            return False
        for path in native["paths"]:
            root, pos, events, end = parse(path["key"])
            bare_or_case = not events if raw == stem else (
                len(events) == 1 and events[0][0].startswith("CASE_") and events[0][1] == "-")
            if (root == lower(stem) and pos == end == "PROPN" and bare_or_case
                    and encodable(path, self.codec)):
                return True
        return False

    def witness(self, words, i):
        raw = words[i]
        if not title(raw):
            return None
        hits = []
        if raw in self.given and i+1 < len(words):
            nxt = words[i+1]
            if surname_form(nxt) in self.registered and self.proper_neighbor(nxt):
                hits.append(("given", nxt))
        if raw in self.registered and i and words[i-1] in self.given and self.proper_neighbor(words[i-1]):
            hits.append(("surname", words[i-1]))
        if len(hits) == 1:
            role, neighbor = hits[0]
            return dict(group=role, neighbor=neighbor, common=bare(raw, "NOUN"), proper=bare(raw, "PROPN"))
        return None

    def score(self, words, index, keys):
        before = self.parent.score(words, index, keys)
        raw = words[index]
        if not keys or not title(raw):
            return before
        winner = min(range(len(keys)), key=lambda j: (-before.total[j], keys[j]))
        if keys[winner] != bare(raw, "NOUN") or bare(raw, "PROPN") not in keys or not self.witness(words, index):
            return before
        j = keys.index(bare(raw, "PROPN"))
        totals, context = list(before.total), list(before.context)
        peak = nextafter(totals[winner], inf)
        context[j] += peak - totals[j]
        totals[j] = peak
        return Scores(tuple(totals), before.local, tuple(context))


def root_ids(path, codec, raw):
    if len(path["parts"]) == 1 and path["parts"][0]["kind"] == "ROOT" and encodable(path, codec):
        return encode_path(path, codec, raw)
    return []


class Ranker:
    def __init__(self, parent, scorer):
        self.parent, self.scorer = parent, scorer
        self.scored = checked_ranker(scorer)

    def update(self, words, i, paths, codec, old):
        raw = words[i]
        if not old or not title(raw) or old["path"]["key"] != bare(raw, "NOUN"):
            return old
        w = self.scorer.witness(words, i)
        if not w:
            return old
        native = self.parent.analyzer.candidates(raw)
        common_ids = root_ids(old["path"], codec, raw)
        if not native["search_complete"] or not common_ids or not any(
                p["key"] == w["proper"] and root_ids(p, codec, raw) for p in paths):
            return old
        before = self.parent.gate.decide(raw, old, True, True)
        if not before["accepted"]:
            return old
        new = self.scored.choose(words, i, paths, codec)
        proper_ids = root_ids(new["path"], codec, raw)
        if new["path"]["key"] != w["proper"] or not proper_ids or proper_ids == common_ids:
            raise ValueError("P191 A3 farklı bir fiziksel özel ad yolu seçemedi")
        return dict(new, **{MARK: dict(w, common_id=common_ids[0], proper_id=proper_ids[0])})

    def choose(self, words, i, paths, codec):
        old = self.parent.ranker.choose(words, i, paths, codec)
        return self.update(words, i, paths, codec, old)


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, frozenset(enabled)

    def decide(self, raw, d, done, can):
        w = d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw, d, done, can)
        ok = w["group"] in self.enabled and d["path"]["key"] == w["proper"] == bare(raw, "PROPN")
        return dict(accepted=ok, reason="P191_NAME_ACCEPT" if ok else "P191_NAME_ABSTAIN",
                    risk_score=None, calibrated_probability=None)


def identity(parent, scorer):
    return dict(a1=parent.a1_contract_id, a3=scorer.model_id, parent_a3=parent.scorer.model_id,
                parent_a2=parent.gate.model_id, calibration=digest(BASE/"calibration.py"))


def bind(parent, scorer, file):
    cfg = read(file)
    if cfg["identity"] != identity(parent, scorer) or not set(cfg["enabled"]) <= set(GROUPS):
        raise ValueError("P191 A2/A3 kimliği uyuşmuyor")
    child = copy(parent)
    child.scorer = scorer
    child.ranker = Ranker(parent, scorer)
    child.gate = BoundGate(Gate(parent.gate, cfg["enabled"]), scorer_id=scorer.model_id,
                           a1_contract_id=parent.a1_contract_id, model_id="P191-A2:"+digest(file))
    return child


def tokenizer(directory):
    directory = Path(directory)
    receipt = read(directory/"receipt.json")["outputs"]
    for name in ("gate.json", "train.json", "calib.json"):
        if digest(directory/name) != receipt[name]:
            raise ValueError("P191 model makbuzu uyuşmuyor " + name)
    parent = p185.tokenizer()
    return bind(parent, Scorer(parent, directory/"train.json"), directory/"gate.json")
