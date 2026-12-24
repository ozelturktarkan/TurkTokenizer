"""Calibrate actual P185-to-PROPN changes on original full paths, by document."""
from collections import Counter
from hashlib import sha256

from boundary_p21 import boundaries
from candidates_p21 import encodable
from context_p21 import MORPH_KINDS, source_view
from experiments.p180_bulk_admission.run import records
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import normalized
from experiments.p191_person_pair.calibration import sentences
from morphology_p21 import source_path
from . import model


def split_documents(plan, cases):
    held = {normalized(r["text"]) for r in cases}
    blocked = {r["document"] for r in cases}
    outside = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    for split in ("calib", "dev"):
        for _, doc, text, _ in sentences(split):
            held.add(normalized(text))
            outside.add(doc)
    docs, repeats = set(), Counter()
    for sent in records(TRAIN):
        doc = sent["document"]
        if doc in outside:
            raise ValueError("TRAIN ile CALIB/DEV belgesi örtüşüyor: " + doc)
        key = normalized(" ".join(t["raw"] for t in sent["tokens"]))
        repeats[key] += 1
        docs.add(doc)
        if key in held:
            blocked.add(doc)
    ordered = sorted(docs - blocked, key=lambda d: sha256(("P206/"+d).encode()).digest())
    roles = {d: ("fit", "threshold")[i % 2] for i, d in enumerate(ordered)}
    if set(roles.values()) != {"fit", "threshold"}:
        raise ValueError("İki ayrı TRAIN belge grubu gerekiyor")
    return roles, blocked & docs, repeats


def proposals(tok, ctx):
    limits = boundaries(ctx)
    for j, u in enumerate(ctx.units):
        if u.kind not in MORPH_KINDS or not limits[j]["allowed"]:
            continue
        words = ctx.words(u)
        if not tok.scorer.witness(words, u.index):
            continue
        raw = words[u.index]
        native = tok.analyzer.candidates(raw)
        d = tok.ranker.choose(words, u.index, native["paths"], tok.codec)
        if d and model.MARK in d:
            w = d[model.MARK]
            accept = tok.gate.decide(raw, d, native["search_complete"], encodable(d["path"], tok.codec))
            yield j, dict(word=raw, group=w["group"], witness=w, key=d["path"]["key"],
                          proposed_id=w["proper_id"], accepted=accept["accepted"])


def outcome(key, ref):
    if ref is None:
        return "unknown"
    return "correct" if key == ref else "wrong"


def policy(evidence):
    active, groups = [], {}
    for group in model.GROUPS:
        detail = {}
        for role in ("fit", "threshold"):
            rows = [r for r in evidence if (r["group"], r["role"]) == (group, role)]
            detail[role] = dict(outcomes=Counter(r["outcome"] for r in rows),
                                documents=len({r["document"] for r in rows}))
        if all(c["documents"] and set(c["outcomes"]) == {"correct"} for c in detail.values()):
            active.append(group)
        groups[group] = detail
    return active, groups


def calibrate(probe, plan, cases, tick):
    roles, blocked, repeats = split_documents(plan, cases)
    evidence = []
    for n, sent in enumerate(records(TRAIN), 1):
        if n % 10000 == 0:
            tick(f"TRAIN kalibrasyonu · {n} cümle")
        doc, tokens = sent["document"], sent["tokens"]
        if doc not in roles:
            continue
        # A contiguous pair needs two title-case stems; the cheap filter also
        # allows attached apostrophes and punctuation within a source token.
        text = " ".join(t["raw"] for t in tokens)
        if sum(c.isupper() for c in text) < 2 or repeats[normalized(text)] != 1:
            continue
        ctx, _, aligned = source_view(tokens)
        for j, row in proposals(probe, ctx):
            ref = None
            if j in aligned:
                t = tokens[aligned[j]]
                if t["quality_status"] == "ORIGINAL" and t["gold"] and t["gold"] == t["original_gold"]:
                    path = source_path(t["gold"])
                    if path and "UNSUPPORTED" not in path["key"]:
                        ref = path["key"]
            evidence.append(dict(**row, document=doc, role=roles[doc], id=sent["id"], unit=j, text=text,
                                 reference=ref, outcome=outcome(row["key"], ref) if row["accepted"] else "veto"))
    enabled, groups = policy(evidence)
    return dict(enabled=enabled, groups=groups, document_roles=roles, excluded_documents=sorted(blocked),
                duplicate_texts=sum(n > 1 for n in repeats.values())), evidence
