"""A2-only admission on the unchanged P181D proposal."""
from functools import lru_cache
from pathlib import Path

from a23.runtime import BoundGate
from experiments.p176_poss_acc_refit.model import parse, target_id
from experiments.p180_bulk_admission.run import read
from experiments.p181_path_support import combined
from experiments.p182_object_scope.model import Observations, pair
from path_ranker_p21 import lower
from stable_p21 import digest


BASE = Path(__file__).resolve().parent
MARK = "p184_compound_evidence"
CHANNELS = ("linked_pair", "genitive_at_end", "compound_roles_at_end")
SOFT = ("P180_BPE", "P181_PATH_VETO")


def word(s):
    parts = s.replace("’", "'").split("'")
    return 1 <= len(parts) <= 2 and all(part.isalpha() for part in parts)


def form(s):
    return lower(s.replace("’", "'"))


class Evidence:
    def __init__(self, analyzer, codec, table):
        self.obs = Observations(analyzer, codec)
        self.codec = codec
        self.pairs = table
        self.owners = set()
        self.heads = set()
        for left, heads in table.items():
            for root, counts in heads.items():
                if counts["linked"] and not counts["other"]:
                    self.owners.add(left)
                    self.heads.add(root)

    @lru_cache(maxsize=8192)
    def owner_kind(self, raw):
        native = self.obs.provider.candidates(raw)
        if not native["search_complete"] or not native["paths"]:
            return None
        kinds = set()
        for p in native["paths"]:
            _, pos, events, end = parse(p["key"])
            if pos not in {"NOUN", "PROPN"} or end not in {"NOUN", "PROPN"}:
                return None
            if not events:
                kinds.add("bare")
            elif events == (("CASE_GEN", "-"),):
                kinds.add("genitive")
            else:
                return None
        return kinds.pop() if len(kinds) == 1 else None

    @lru_cache(maxsize=8192)
    def possible_verbal_owner(self, raw):
        native = self.obs.provider.candidates(raw)
        if not native["search_complete"]:
            return True
        for p in native["paths"]:
            _, pos, events, _ = parse(p["key"])
            if pos == "VERB" and any(m.startswith(("VN_", "PART_")) for m, _ in events) and any(
                    m.startswith("POSS_") for m, _ in events):
                return True
        return False

    def channel(self, words, i, root):
        if not i or not word(words[i-1]):
            return None
        left = form(words[i-1])
        counts = self.pairs.get(left, {}).get(root, {})
        if counts.get("other"):
            return None
        if counts.get("linked"):
            if i+1 < len(words) and word(words[i+1]) and self.possible_verbal_owner(words[i+1]):
                return None
            return "linked_pair"
        # A following verb/participle can take the genitive as its own subject.
        # Only a closed phrase can generalize beyond an attested dependency.
        if i+1 < len(words) and words[i+1] not in (".", "!", "?"):
            return None
        kind = self.owner_kind(words[i-1])
        if kind == "genitive":
            return "genitive_at_end"
        if kind == "bare" and left in self.owners and root in self.heads:
            return "compound_roles_at_end"
        return None

    def attach(self, words, i, decision):
        if not decision:
            return decision
        key = decision["path"]["key"]
        keys = pair(key)
        if not keys or key != keys[0]:
            return decision
        root = parse(key)[0]
        channel = self.channel(words, i, root)
        if not channel:
            return decision
        raw = words[i]
        ids = self.obs.ids(raw, keys)
        if not ids or target_id(decision["path"], self.codec, raw) != ids[0]:
            return decision
        return dict(decision, **{MARK: dict(channel=channel, left=words[i-1], root=root,
                                            key=key, suffix_id=ids[0])})


class Ranker:
    def __init__(self, parent, evidence):
        self.parent, self.evidence = parent, evidence

    def choose(self, words, i, paths, codec):
        return self.evidence.attach(words, i, self.parent.choose(words, i, paths, codec))


def bucket(old, decision):
    if old["accepted"] or old["reason"] not in SOFT or not decision:
        return None
    witness = decision.get(MARK)
    if witness and witness["key"] == decision["path"]["key"]:
        return old["reason"] + "/" + witness["channel"]
    return None


def admit(old, decision, enabled):
    group = bucket(old, decision)
    if group and group in enabled:
        return dict(accepted=True, reason="P184_" + group, risk_score=None, calibrated_probability=None)
    return old


class Gate:
    def __init__(self, parent, enabled):
        self.parent, self.enabled = parent, set(enabled)

    def decide(self, raw, decision, done, can):
        old = self.parent.decide(raw, decision, done, can)
        return admit(old, decision, self.enabled)


def identity(parent):
    return dict(a1=parent.a1_contract_id, a3=parent.scorer.model_id, parent_gate=parent.gate.model_id,
                rule=digest(BASE/"model.py"))


def bind(parent, out):
    model = read(out/"gate.json")
    if model["identity"] != identity(parent) or model["witnesses"] != digest(out/"train-pairs.json"):
        raise ValueError("P184 A1/A3, temel kapı veya tamlama kanıtı uyuşmuyor")
    delegate = Gate(parent.gate.delegate, model["enabled"])
    gate = BoundGate(delegate, scorer_id=parent.scorer.model_id, a1_contract_id=parent.a1_contract_id,
                     model_id="P184:" + digest(out/"gate.json"))
    return gate


def tokenizer(out):
    out = Path(out)
    parent = combined.tokenizer()
    gate = bind(parent, out)
    evidence = Evidence(parent.analyzer, parent.codec, read(out/"train-pairs.json"))
    parent.ranker = Ranker(parent.ranker, evidence)
    parent.gate = gate
    return parent
