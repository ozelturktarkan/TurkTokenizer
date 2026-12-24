"""Move counts in an A2-only copy. Ranker, learned weights and cutoffs stay frozen."""
from collections import ChainMap, Counter
from copy import copy

from a23.runtime import BoundGate
from experiments.p208_context_signals.lexicon import lower
from experiments.p208_context_signals.signals import TOKEN, bare_title
from experiments.p220_document_name.rules import ORG_HEADS
from morphology_p21 import make_path


HEADS = ORG_HEADS | {"caddesi", "sokağı", "stadı", "belediyesi", "üniversitesi", "atölyesi", "müzesi"}
TITLES = {"milletvekili", "başkan", "gazeteci", "mimar", "bakan", "bakanı", "başkanı", "müdürü", "şair"}
DETACHED = {"na", "ne", "nın", "nin", "nun", "nün", "nda", "nde", "ndan", "nden"}


def person_context(text, start, end, given):
    left = TOKEN.findall(text[:start])
    right = [lower(w).replace("’", "'").split("'")[0] for w in TOKEN.findall(text[end:])[:2]]
    if right and (right[0] in HEADS or right[0] in DETACHED or right == ["resim", "atölyesi"]):
        return False, "kurum, yer veya ayrı yazılan ek"
    if not left:
        return False, "solda kişi tanığı yok"
    peer = left[-1]
    before = tuple(lower(w) for w in left[:-1][-3:])
    if bare_title(peer) and (lower(peer) in given or before[-2:] == ("müdür", "yardımcısı")
                             or (before and before[-1] in TITLES)):
        return True, "bitişik ön ad: " + peer
    if lower(peer) in TITLES or tuple(map(lower, left[-2:])) in {("dr", "."), ("prof", ".")}:
        return True, "bitişik unvan"
    return False, "yerel kişi tanığı yok"


def counts_for(donors, excluded_doc=None, excluded_texts=frozenset()):
    return Counter((r["raw"], r["original_key"], r["corrected_key"]) for r in donors
                   if r["document"] != excluded_doc and r["mark"] not in excluded_texts)


def revised_frequencies(original, counts):
    words, paths = {}, {}
    for (raw, old, new), n in counts.items():
        if not n:
            continue
        if n < 0 or old == new:
            raise ValueError("Geçersiz düzeltme sayısı")
        local = words.setdefault(raw, original["words"][raw].copy())
        for mapping in (local, paths):
            if mapping is paths:
                for k in (old, new):
                    paths.setdefault(k, original["paths"].get(k, 0))
            if mapping.get(old, 0) < n:
                raise ValueError("Düzeltme sayısı donmuş sıklığı aşıyor: " + raw)
            mapping[old] -= n
            mapping[new] = mapping.get(new, 0) + n
    return dict(original, words=ChainMap(words, original["words"]), paths=ChainMap(paths, original["paths"]))


def corrected_gate(bound, counts, identity):
    # All three P181 branches consult the same P180 parent. Rebind all three
    # or its witness veto could accidentally use the original A2 frequencies.
    owner = copy(bound.delegate)
    compound = owner.parent = copy(owner.parent)
    combined = compound.parent = copy(compound.parent)
    parent = combined.parent = copy(combined.parent)
    gate = parent.base = copy(parent.base)
    gate.frequencies = revised_frequencies(gate.frequencies, counts)
    for attr in ("witness", "functional"):
        branch = copy(getattr(combined, attr))
        branch.parent = parent
        setattr(combined, attr, branch)
    return BoundGate(owner, scorer_id=bound.scorer_id, a1_contract_id=bound.a1_contract_id, model_id=identity)


def evaluate_arm(gate, raw, decision, baseline, ids, unique, complete, supported):
    if (baseline.get("reason") != "P180_BPE" or not raw.isalpha() or not supported
            or not complete or not unique or len(ids) != 1
            or decision["path"]["key"] != make_path(raw, "PROPN", [], "PROPN")["key"]):
        return baseline
    return gate.decide(raw, decision, complete, True)
