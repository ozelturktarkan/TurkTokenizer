"""Direct plural possessors. The runtime receives only raw words and frozen A1 paths."""
from copy import copy
from functools import lru_cache
from math import inf, nextafter
from pathlib import Path

from a23.runtime import BoundGate, Scores, checked_ranker
from candidates_p21 import encodable
from experiments.p185_plural_owner import model as p185
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p187_direct_owner"
GROUPS = ("pronoun/adjacent", "nominal/adjacent", "pronoun/clitic", "nominal/clitic")
form = p185.p184.form


def owner_position(words, i):
    if i < 1 or not form(words[i]).endswith(("ları", "leri")):
        return None
    clitic = form(words[i-1]) in ("de", "da")
    j = i - 1 - int(clitic)
    if j < 0 or not form(words[j]).endswith(("ların", "lerin", "larının", "lerinin")):
        return None
    return j, "clitic" if clitic else "adjacent"


class Scorer:
    def __init__(self, parent):
        self.parent = parent.scorer
        self.attachment = parent.ranker.evidence
        self.compound = parent.ranker.parent.evidence
        self.a1_contract_id = parent.a1_contract_id
        self.model_id = "P187:" + digest(BASE/"model.py") + ":" + self.parent.model_id + ":" + parent.gate.model_id

    @lru_cache(maxsize=4096)
    def inspect(self, words, i, key):
        position = owner_position(words, i)
        other = p185.plural_alternative(key)
        if position is None:
            return None, "NO_LOCAL_OWNER"
        if other is None:
            return None, "OLD_PATH_OUTSIDE_PAIR"
        j, shape = position
        raw = words[i]
        # A genitive can instead be the subject of the following verbal noun.
        right = i+1
        if right < len(words) and form(words[right]) in ("da", "de", "çok", "tekrar", "yeniden", "hemen"):
            right += 1
        if right < len(words) and p185.p184.word(words[right]) and self.compound.possible_verbal_owner(words[right]):
            return None, "POSSIBLE_VERBAL_OWNER"
        owner_type = self.attachment.owner(words, j)
        if not owner_type and form(words[j]).endswith(("larının", "lerinin")):
            # A possessed genitive may itself be the possessor. Its own nominal
            # plural must be explicit on the admitted path.
            obs = self.attachment.obs
            native = obs.provider.candidates(words[j])
            chosen = self.attachment.ranker.choose(words, j, native["paths"], obs.codec)
            if chosen and native["search_complete"]:
                _, pos, events, end = p185.parse(chosen["path"]["key"])
                if (pos == end == "NOUN" and len(events) == 3 and events[0] == p185.PL
                        and events[1] in (p185.SING, p185.PLUR) and events[2] == p185.GEN
                        and self.attachment.gate.decide(words[j], chosen, True, encodable(chosen["path"], obs.codec))["accepted"]):
                    owner_type = "nominal"
        if owner_type is None:
            return None, "OWNER_PATH_UNCONFIRMED"
        ids = self.attachment.obs.ids(raw, (key, other))
        if ids:
            return dict(owner=words[j], owner_index=j, group=owner_type+"/"+shape, key=key, rival=other,
                        singular_id=ids[0], plural_id=ids[1]), "SAME_ROOT_PHYSICAL_PAIR"
        return None, "MISSING_PHYSICAL_PAIR"

    def witness(self, words, i, key):
        return self.inspect(words, i, key)[0]

    def score(self, words, index, keys):
        before = self.parent.score(words, index, keys)
        if not keys or owner_position(words, index) is None:
            return before
        first = min(range(len(keys)), key=lambda j: (-before.total[j], keys[j]))
        w = self.witness(tuple(words), index, keys[first])
        if not w or w["rival"] not in keys:
            return before
        j = keys.index(w["rival"])
        total, context = list(before.total), list(before.context)
        peak = nextafter(total[first], inf)
        context[j] += peak - total[j]
        total[j] = peak
        return Scores(tuple(total), before.local, tuple(context))


class Ranker:
    def __init__(self, parent, scorer):
        self.parent, self.scorer = parent, scorer
        self.ranker = checked_ranker(scorer)

    def choose(self, words, i, paths, codec):
        old = self.parent.choose(words, i, paths, codec)
        if not old or owner_position(words, i) is None:
            return old
        w = self.scorer.witness(tuple(words), i, old["path"]["key"])
        if not w or not any(p["key"] == w["rival"] for p in paths):
            return old
        if p185.target_id(old["path"], codec, words[i]) != w["singular_id"]:
            raise ValueError("Başlangıçtaki fiziksel tekil sahip yolu uyuşmuyor")
        new = self.ranker.choose(words, i, paths, codec)
        if new["path"]["key"] != w["rival"] or p185.target_id(new["path"], codec, words[i]) != w["plural_id"]:
            raise ValueError("A3 çoğul yol veya fiziksel ek ID uyuşmazlığı")
        return dict(new, **{MARK: w})


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, frozenset(enabled)

    def decide(self, raw, d, done, can):
        w = d.get(MARK) if d else None
        if not w:
            return self.parent.decide(raw, d, done, can)
        accept = w["rival"] == d["path"]["key"] and w["group"] in self.enabled
        return dict(accepted=accept, reason="P187_DIRECT_ACCEPT" if accept else "P187_DIRECT_ABSTAIN",
                    risk_score=None, calibrated_probability=None)


def identity(parent, scorer):
    return dict(a1=parent.a1_contract_id, scorer=scorer.model_id, parent_a3=parent.scorer.model_id,
                parent_a2=parent.gate.model_id, calibration=digest(BASE/"calibration.py"))


def bind(parent, scorer, path):
    cfg = p185.p184.read(path)
    if cfg["identity"] != identity(parent, scorer) or not set(cfg["enabled"]) <= set(GROUPS):
        raise ValueError("P187 A2/A3 kimliği uyuşmuyor")
    child = copy(parent)
    child.scorer = scorer
    child.ranker = Ranker(parent.ranker, scorer)
    child.gate = BoundGate(Gate(parent.gate.delegate, cfg["enabled"]), scorer_id=scorer.model_id,
                           a1_contract_id=scorer.a1_contract_id, model_id="P187-A2:"+digest(path))
    return child
