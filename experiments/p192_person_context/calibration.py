"""Fit a conservative gate on document-disjoint IMST TRAIN; audit native CALIB separately."""
from collections import Counter
from hashlib import sha256

from a23.runtime import BoundGate
from boundary_p21 import boundaries
from candidates_p21 import encodable
from context_p21 import MORPH_KINDS, prepare_text, signature
from experiments.p181_path_support.run import context
from experiments.p182_object_scope.training import aligned, blocks, normalized
from experiments.p191_person_pair.calibration import exclusions, sentences
from experiments.p192_person_context import model
from stable_p21 import ROOT

IMST = ROOT/"data/a1a2a3-sources-v1/IMST/tr_imst-ud-train.conllu"


def policy(rows):
    enabled, detail = [], {}
    for group in model.GROUPS:
        counts = {role: Counter(r["outcome"] for r in rows if (r["group"], r["role"]) == (group, role))
                  for role in ("fit", "threshold")}
        reasons = [role+"_"+("conflict" if sum(c.values()) > c["correct"] else "no_witness")
                   for role,c in counts.items() if sum(c.values()) != c["correct"] or not c["correct"]]
        if not reasons:
            enabled.append(group)
        detail[group] = dict(counts=counts, reason=", ".join(reasons) or "enabled")
    return dict(enabled=enabled, groups=detail)


def decisions(ctx, parent, scorer, ranker):
    limits = boundaries(ctx)
    for j,u in enumerate(ctx.units):
        if u.kind not in MORPH_KINDS or not limits[j]["allowed"]:
            continue
        words = ctx.words(u)
        if not scorer.witness(words,u.index):
            continue
        raw = words[u.index]
        native = parent.analyzer.candidates(raw)
        d = ranker.choose(words,u.index,native["paths"],parent.codec)
        if d and model.MARK in d:
            yield j,u,raw,d,native["search_complete"],encodable(d["path"],parent.codec)


def ud_outcome(raw, t):
    if t is None:
        return "unaligned"
    if t[1] != raw or "_" in (t[2], t[3]):
        return "unknown"
    if t[3] != "PROPN" or model.pair.lower(t[2]) != model.pair.lower(raw):
        return "wrong"
    feats = set(t[5].split("|"))
    if not {"Case=Nom","Number=Sing"} <= feats:
        return "unknown" if t[5] == "_" else "wrong"
    if feats - {"Case=Nom","Number=Sing","Person=3"}:
        return "unknown"
    return "correct"


def calibrate(parent, scorer, plan, cases):
    held, _ = exclusions(plan, cases)
    blocked = {r["document"] for r in cases if r["document"].startswith("IMST:")}
    external = set(plan["context_by_id"].values())
    docs, repeats = set(), Counter()
    for doc,meta,_ in blocks(IMST):
        group, text = "IMST:"+(doc or "all"), meta["text"]
        key = normalized(text)
        docs.add(group)
        repeats[key] += 1
        if key in held or signature(prepare_text(text)) in external:
            blocked.add(group)
    ordered = sorted(docs-blocked, key=lambda d: sha256(("P192/"+d).encode()).digest())
    roles = {d:("fit","threshold")[i%2] for i,d in enumerate(ordered)}
    ranker = model.Ranker(parent,scorer)
    probe = BoundGate(model.Gate(parent.gate,model.GROUPS), scorer_id=scorer.model_id,
                      a1_contract_id=parent.a1_contract_id, model_id="P192-A2-PROBE")
    evidence, filtered = [], Counter()
    for doc,meta,rows in blocks(IMST):
        group, text = "IMST:"+(doc or "all"), meta["text"]
        if group not in roles or repeats[normalized(text)] != 1:
            continue
        ctx = prepare_text(text)
        offsets = aligned(text,rows)
        tokens = {offsets[t[0]]:t for t in rows if t[0] in offsets}
        for j,u,raw,d,done,can in decisions(ctx,parent,scorer,ranker):
            guard = probe.decide(raw,d,done,can)
            if not guard["accepted"]:
                filtered[guard["reason"]] += 1
                continue
            w = d[model.MARK]
            t = tokens.get((u.start,u.end))
            evidence.append(dict(id=meta["sent_id"], document=group, text=text, unit=j, word=raw,
                                 role=roles[group], group=w["group"], witness=w, key=d["path"]["key"],
                                 reference=t[1:6] if t else None, outcome=ud_outcome(raw,t)))
    return dict(policy(evidence), document_roles=roles, excluded_documents=sorted(blocked),
                duplicate_texts=sum(n>1 for n in repeats.values()), blocked_by_runtime=filtered), evidence


def native_audit(parent,child):
    evidence = []
    for sid,doc,text,rows in sentences("calib"):
        ctx = context(text)
        refs = {r["unit"]:r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        for j,u,raw,d,done,can in decisions(ctx,parent,child.scorer,child.ranker):
            ref = refs.get(j)
            if ref and (ref["raw"],ref["start"],ref["end"]) != (raw,u.start,u.end):
                raise ValueError("CALIB konumu değişti "+sid)
            gold = ref["gold_key"] if ref and ref["source_label_resolved"] else None
            verdict = child.gate.decide(raw,d,done,can)
            outcome = ("correct" if gold == d["path"]["key"] else "wrong") if gold else "unknown"
            evidence.append(dict(id=sid, document=doc, unit=j, word=raw, text=text, reference=gold,
                                 witness=d[model.MARK], outcome=outcome, **verdict))
    return evidence
