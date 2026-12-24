"""Separate the archived TRAIN features, 72 gate opportunities and 82 comparison contexts."""
from collections import Counter, defaultdict
import json

from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p252_agreement_gate.material import calib_items, partitions
from experiments.p253_cok_context import pilot as previous
from path_ranker_p21 import lower
from stable_p21 import ROOT, digest
from .model import ADV, BASE, FEATURES

P253 = previous.BASE / "runs/20261215T050239990404Z"
FIT_FILES = ("crossfit.json","crossfit-receipt.json","calibration.json","gate.json")
N_FOLDS = 5


def verify_inputs():
    prep = BASE/"preparation.json"
    for name, sha in read(prep)["inputs"].items():
        if digest(ROOT/name) != sha:
            raise ValueError("P254 girdisi değişti " + name)
    old = digest(previous.BASE/"preparation.json")
    verified(P253/"receipt.json",old,previous.OUTPUTS)
    verified(P253/"fit-receipt.json",old,previous.FIT_FILES)
    return digest(prep)


def training_rows():
    src = read(P253/"train.json")
    gate = read(P253/"gate.json")
    docs, signatures = partitions()
    external = set(signatures.values())
    if (src["features"] != list(FEATURES) or gate["features"] != src["features"]
            or src["model"] != gate["model"] or gate["key"] != ADV
            or gate["train"] != digest(P253/"train.json")):
        raise ValueError("P253 öğrenme kaydı farklı")
    rows = [r for r in src["examples"] if r["values"] is not None]
    seen = set()
    for r in rows:
        loc = r["id"],r["unit"]
        if (loc in seen or r["document"] not in docs["train"] or r["signature"] in external
                or len(r["values"]) != len(FEATURES) or lower(r["raw"]) != "çok"
                or not r["gold_key"] or r["status"] != ("correct" if r["gold_key"] == ADV else "wrong")):
            raise ValueError("P254 TRAIN konumu farklı " + r["id"])
        seen.add(loc)
    if len(rows) != 1385 or len({r["document"] for r in rows}) != 212:
        raise ValueError("P254 TRAIN kapsamı eksik")
    return rows


def assign_folds(rows, count=N_FOLDS):
    """Join documents transitively if any two share a P21 context signature."""
    size = Counter(r["document"] for r in rows)
    parent = {d:d for d in size}
    def root(doc):
        while doc != parent[doc]:
            parent[doc] = parent[parent[doc]]
            doc = parent[doc]
        return doc

    owner = {}
    for r in rows:
        a = root(r["document"])
        b = root(owner.setdefault(r["signature"],r["document"]))
        parent[max(a,b)] = min(a,b)
    components = defaultdict(list)
    for doc in sorted(size):
        components[root(doc)].append(doc)
    if len(components) < count:
        raise ValueError("P254 ayrılabilir belge grubu yetersiz")
    # Balance by row count only. Reference classes are never used in assignment.
    bundles = [(sum(size[d] for d in docs),docs) for docs in components.values()]
    loads, result = [0]*count, {}
    for n, docs in sorted(bundles,key=lambda x:(-x[0],x[1])):
        fold = min(range(count),key=lambda i:loads[i])
        loads[fold] += n
        result.update({d:fold for d in docs})
    return result


def split_fold(rows, assignment, fold):
    fit, held = [], []
    for r in rows:
        (held if assignment[r["document"]] == fold else fit).append(r)
    if not fit or not held or any({r[k] for r in fit} & {r[k] for r in held}
                                 for k in ("document","signature","id")):
        raise ValueError("P254 belge veya bağlam sızıntısı")
    return fit, held


def shared_rows():
    rows = read(P253/"calibration.json")["rows"]
    if (len({(r["id"],r["unit"]) for r in rows}) != 72
            or Counter(r["split"] for r in rows) != {"fit":33,"threshold":39}):
        raise ValueError("P254 ortak CALIB paneli farklı")
    return rows


def contrast_refs():
    """Only called after the gate is sealed, or for a structure-only preflight."""
    shared = {(r["id"],r["unit"]):r for r in shared_rows()}
    other = []
    for item in calib_items():
        for i,ref in item["refs"].items():
            if lower(ref["raw"]) != "çok" or ref["source_alignment"] != "EXACT_WORD":
                continue
            key = item["id"],i
            if key in shared:
                old = shared.pop(key)
                if (any(old[k] != ref[k] for k in ("raw","start","end","gold_key"))
                        or old["document"] != item["document"] or old["split"] != item["split"]):
                    raise ValueError("P254 ortak referans farklı")
                continue
            if not ref["source_label_resolved"] or not ref["gold_key"]:
                raise ValueError("P254 belirsiz karşılaştırma etiketi")
            other.append(dict(id=item["id"],unit=i,document=item["document"],split=item["split"],
                              text=item["text"],raw=ref["raw"],start=ref["start"],end=ref["end"],
                              gold_key=ref["gold_key"],role=json.loads(ref["gold_key"])[-1],
                              status="correct" if ref["gold_key"] == ADV else "wrong"))
    if (shared or len(other) != 82 or len({(r["id"],r["unit"]) for r in other}) != 82
            or Counter(r["role"] for r in other) != dict(ADV=39,DET=32,ADJ=9,PROPN=2)):
        raise ValueError("P254 ayrı CALIB paneli farklı")
    return other
