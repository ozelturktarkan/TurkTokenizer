"""P21 candidate scores with a narrowly scoped mask on the left BAG suffix feature."""
from functools import lru_cache
import json
from pathlib import Path
from types import SimpleNamespace

from a23.runtime import BoundGate, P21Scorer, Scores, p21_gate
from a23.model_p168 import Proofs as VectorProofs, Tokenizer, ranker
from experiments.p167_scoped_a2.provenance import fingerprint
from path_ranker_p21 import BASE_DIMENSIONS, descriptors, feature_groups, hash_feature, lower
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
POSS, ACC = "POSS_3_SING", "CASE_ACC"
PARTS = ((("PART_AN", "NOUN"),), (("PART_AN", "ADJ"), ("ZERO_NOUN", "NOUN")))
MODEL_VERSION = "P175-BOUND-GENITIVE-A2-1"


def window(words, i):
    # A whole initial nominal phrase (up to two modifiers), converb and comma,
    # then a locative, a modifier, the participle and an infinitive.
    if i is None or i < 6 or i+1 >= len(words) or words[i-3] != ",":
        return None
    head = i-5
    owner = head-1
    while owner > 0 and words[owner-1].isalpha():
        owner -= 1
        if head-owner > 3:
            return None
    if owner and words[owner-1] not in (".", ";", "!", "?"):
        return None
    if not all(w.isalpha() for w in (*words[owner:i-3], *words[i-2:i+2])):
        return None
    return owner, head


@lru_cache(maxsize=8192)
def path(key):
    root, pos, events, final = json.loads(key)
    return root, pos, tuple(map(tuple, events)), final


def paired_participles(keys):
    stems = {}
    roots = set()
    for key in keys:
        root, pos, events, final = path(key)
        if pos != "VERB" or final != "NOUN" or events[:-1] not in PARTS or events[-1] not in ((POSS,"-"), (ACC,"-")):
            return False
        roots.add(root)
        stems.setdefault(events[:-1], set()).add(events[-1][0])
    return len(roots) == 1 and all(pair == {POSS, ACC} for pair in stems.values())


def native_keys(provider, raw):
    native = provider.candidates(raw)
    return tuple(sorted({p["key"] for p in native["paths"]})) if native["search_complete"] else ()


def attachment(words, i, keys, provider, base):
    span = window(words, i)
    if span is None or not paired_participles(keys):
        return None
    owner, head = span
    if set(keys) != set(native_keys(provider, words[i])):
        return None
    roles = {}
    def readings(j):
        candidates = native_keys(provider, words[j])
        if not candidates:
            return (), None
        scores = base.score(words, j, candidates).total
        winners = [key for key, score in zip(candidates, scores) if score == max(scores)]
        if len(winners) != 1:
            return (), None
        roles[j] = winners[0]
        return tuple(map(path, candidates)), path(winners[0])

    _, gen = readings(owner)
    if not gen or gen[1:] != ("NOUN", (("CASE_GEN","-"),), "NOUN"):
        return None
    for j in range(owner+1, head):
        _, mod = readings(j)
        if not mod or mod[1:] not in (("DET", (), "DET"), ("ADJ", (), "ADJ")):
            return None
    heads, top = readings(head)
    tails = {(("POSS_2_SING","-"),(ACC,"-")), ((POSS,"-"),(ACC,"-"))}
    if not top or top[2][-2:] != ((POSS,"-"),(ACC,"-")) or not all(
            p[3] == "NOUN" and p[2][-2:] in tails for p in heads):
        return None
    # The converb closes the first clause. Its reading, the locative, and
    # the narrow pilot's object-taking infinitive must be unambiguous.
    for j, pos, events, final in ((i-4,"VERB",(("CONV_IP","ADV"),),"ADV"),
                                 (i-2,"NOUN",(("CASE_LOC","-"),),"NOUN"),
                                 (i+1,"VERB",(("INF_MAK","NOUN"),),"NOUN")):
        options, selected = readings(j)
        if len(options) != 1 or selected[1:] != (pos, events, final):
            return None
    if path(roles[i+1])[0] != "bul":
        return None
    _, mod = readings(i-1)
    if not mod or mod[1:] not in (("ADJ", (), "ADJ"), ("ADV", (), "ADV")):
        return None
    return {"owner":owner, "head":head, "words":[words[owner],words[head]],
            "p21_neighbour_paths":roles}


def bucket(text):
    return hash_feature(text) % BASE_DIMENSIONS


def remove_owner_suffix(ranker, words, i, keys, before, owner):
    # Replacing this one remote occurrence only affects BAG-1. Recomputing the
    # retained buckets preserves repetitions and collisions with other features.
    totals, contexts, removed = [], [], []
    prefix = "BAG-1=" + lower(words[owner]) + "|"
    for k, total, context in zip(keys, before.total, before.context, strict=True):
        _, final, _, _, mids = descriptors(k)
        suffix_index = bucket(prefix + "M=" + mids[-1])
        serial = 0
        while True:
            marker = f"<p175-{serial}>"
            if all(bucket("BAG-1="+marker+"|"+t) != suffix_index for t in ("P="+final, "M="+mids[-1])):
                break
            serial += 1
        masked = (*words[:owner], marker, *words[owner+1:])
        _, surviving = feature_groups(masked, i, {"key": k})
        # Common POS evidence from this very owner remains, including a possible
        # hash collision with the candidate-specific suffix indicator.
        retained = {v % BASE_DIMENSIONS for v in surviving} | {bucket(prefix + "P=" + final)}
        if suffix_index in retained:
            weight = 0.
        else:
            weight = float(ranker.weights[BASE_DIMENSIONS + suffix_index])
        totals.append(total-weight)
        contexts.append(context-weight)
        removed.append(weight)
    return Scores(tuple(totals), before.local, tuple(contexts)), removed


class Scorer:
    def __init__(self, base=None, provider=None):
        from typed_candidates_p21 import Analyzer
        self.base = base or P21Scorer()
        self.provider = provider or Analyzer()
        self.a1_contract_id = self.base.a1_contract_id
        self.model_id = "P175:" + digest(Path(__file__)) + ":" + self.base.model_id

    def transform(self, words, i, keys, before):
        link = attachment(words, i, keys, self.provider, self.base)
        if link is None:
            return before, None
        after, weights = remove_owner_suffix(self.base.ranker, words, i, keys, before, link["owner"])
        return after, dict(link, removed_weights=dict(zip(keys, weights)))

    def score(self, words, index, keys):
        return self.transform(words, index, keys, self.base.score(words, index, keys))[0]


class Proofs(VectorProofs):
    def __init__(self, scorer):
        super().__init__(scorer)
        self.identity = ("P175-VECTOR-PROOF-1", *self.identity[1:])

    def unchanged(self, words, i, row):
        if words[i] != row["raw"] or window(words, i) is not None:
            raise ValueError("P175_SCOPE_PROOF")
        decision = row["decision"]
        return self._seal(words[i], decision, decision, False, "no_window") if decision else None


class Router:
    def __init__(self, proofs, old, fitted):
        self.proofs, self.old, self.fitted = proofs, old, fitted

    def decide(self, raw, decision, search_complete, can_encode):
        changed, plain = self.proofs.resolve(raw, decision)
        delegate = self.fitted if changed else self.old
        return dict(delegate.decide(raw, plain, search_complete, can_encode),
                    p175_branch="P175_FIT" if changed else "P21_UNCHANGED")


def load_gate(scorer, directory, proofs=None):
    from confidence_p21 import Gate
    file = Path(directory) / "admission-model.json"
    model = json.loads(file.read_text(encoding="utf8"))
    if (model["version"], model["scorer_id"], model["a1_contract_id"]) != (
            MODEL_VERSION, scorer.model_id, scorer.a1_contract_id):
        raise ValueError("P175_A2_A3_MISMATCH")
    old = p21_gate(scorer.base)
    proofs = proofs or Proofs(scorer)
    delegate = Gate()
    delegate.model = model
    fit_id = "P175-fit:" + digest(file)
    gate = BoundGate(Router(proofs, old, delegate), scorer_id=scorer.model_id,
                     a1_contract_id=scorer.a1_contract_id,
                     model_id="P175:" + fingerprint((scorer.model_id, old.model_id, fit_id)))
    return SimpleNamespace(scorer=scorer, proofs=proofs, gate=gate, fit_id=fit_id)


def tokenizer(directory):
    return Tokenizer(load_gate(Scorer(), directory))
