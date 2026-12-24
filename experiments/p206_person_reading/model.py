"""An opt-in bare personal-name reading on top of the frozen P185 tokenizer."""
from copy import copy
from functools import lru_cache
from pathlib import Path

from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p176_poss_acc_refit.model import parse
from experiments.p185_plural_owner import model as p185
from experiments.p191_person_pair import model as pair
from experiments.p192_person_context import syntax
from stable_p21 import digest

BASE = Path(__file__).resolve().parent
MARK = "p206_person_reading"
GROUPS = tuple(f"{cue}/{role}" for cue in ("title", "action", "speech") for role in ("given", "surname"))


def person_cue(words, j, locative):
    if j < 0 or j + 1 >= len(words):
        return None
    cue = syntax.attachment(words, j)
    if cue:
        return ("speech", cue[1]) if cue[1] == "alıntı ve söyleme fiili" else cue
    # A sentence-initial possessed locative can introduce a speaker. Only
    # remove it from the name-span check for an actual attributed quotation.
    if (j == 1 and pair.title(words[0]) and syntax.quoted_speech(tuple(words[j+2:]))
            and locative(words[0])):
        cue = syntax.attachment(words[1:], 0)
        if cue == ("action", "alıntı ve söyleme fiili"):
            return "speech", cue[1]
    return None


class Scorer(pair.Scorer):
    def __init__(self, parent, enabled):
        self.parent, self.provider, self.codec = parent.scorer, parent.analyzer, parent.codec
        self.a1_contract_id = parent.a1_contract_id
        self.enabled = frozenset(enabled)
        if not self.enabled <= set(GROUPS):
            raise ValueError("Bilinmeyen kişi bağlamı")
        self.model_id = ":".join(("P206", parent.gate.model_id, self.parent.model_id,
                                  digest(BASE/"model.py"), digest(pair.BASE/"model.py"),
                                  digest(Path(syntax.__file__)), ",".join(sorted(self.enabled))))

    @lru_cache(maxsize=1024)
    def locative(self, raw):
        native = self.provider.candidates(raw)
        if not native["search_complete"]:
            return False
        found = False
        for p in native["paths"]:
            _, pos, events, end = parse(p["key"])
            if pos == "PROPN":
                return False
            if (pos == end == "NOUN" and len(events) >= 2
                    and events[-2:] == (("POSS_1_SING", "-"), ("CASE_LOC", "-")) and encodable(p, self.codec)):
                found = True
        return found

    def witness(self, words, i):
        raw = words[i]
        if not self.enabled or not pair.title(raw):
            return None
        hits = []
        for j, role, k in ((i, "given", i+1), (i-1, "surname", i-1)):
            cue = person_cue(words, j, self.locative)
            if cue and self.proper_neighbor(words[k]):
                hits.append(dict(group=f"{cue[0]}/{role}", cue=cue[1], neighbor=words[k],
                                 common=pair.bare(raw, "NOUN"), proper=pair.bare(raw, "PROPN")))
        if len(hits) == 1 and hits[0]["group"] in self.enabled:
            return hits[0]
        return None


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, frozenset(enabled)

    def decide(self, raw, d, done, can):
        if not d or MARK not in d:
            return self.parent.decide(raw, d, done, can)
        w = d[MARK]
        ok = (done and can and w["group"] in self.enabled and w["proper_id"] != w["common_id"]
              and d["path"]["key"] == w["proper"] == pair.bare(raw, "PROPN"))
        return dict(accepted=ok, reason="P206_PERSON_ACCEPT" if ok else "P206_PERSON_ABSTAIN",
                    calibrated_probability=None, risk_score=None)


class Ranker(pair.Ranker):
    def update(self, words, i, paths, codec, old):
        proposed = super().update(words, i, paths, codec, old)
        if proposed is old:
            return old
        name_check = proposed.get("known_name_ambiguity")
        if not name_check or name_check.get("veto") or not proposed.get("context_evidence"):
            return old
        proposed[MARK] = proposed.pop(pair.MARK)
        return proposed


def bind(parent, enabled, gate_id):
    child = copy(parent)
    child.scorer = Scorer(parent, enabled)
    child.gate = BoundGate(Gate(parent.gate, enabled), scorer_id=child.scorer.model_id,
                           a1_contract_id=parent.a1_contract_id, model_id=gate_id)
    child.ranker = Ranker(parent, child.scorer)
    return child


def from_gate(parent, path):
    cfg = pair.read(path)
    child = bind(parent, cfg["enabled"], "P206-A2:"+digest(path))
    if (cfg["a1"], cfg["a3"], cfg["parent_a2"], cfg["evidence"], cfg["calibration"]) != (
            child.a1_contract_id, child.scorer.model_id, parent.gate.model_id,
            digest(path.with_name("evidence.json")), digest(BASE/"calibration.py")):
        raise ValueError("P206 kapısı, kaynak veya kanıt özeti uyuşmuyor")
    return child


def tokenizer(directory):
    directory = Path(directory)
    outputs = pair.read(directory/"receipt.json")["outputs"]
    for name in ("gate.json", "evidence.json"):
        if digest(directory/name) != outputs[name]:
            raise ValueError("P206 makbuzu uyuşmuyor " + name)
    return from_gate(p185.tokenizer(), directory/"gate.json")
