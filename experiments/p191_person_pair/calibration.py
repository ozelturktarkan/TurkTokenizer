"""Build first-name witnesses from TRAIN and fit the changed-path gate on separate CALIB documents."""
from collections import Counter, defaultdict
from itertools import groupby

from boundary_p21 import boundaries
from candidates_p21 import encodable
from context_p21 import MORPH_KINDS, signature
from experiments.p180_bulk_admission.run import P21, records
from experiments.p181_path_support.run import context, label
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import normalized
from morphology_p21 import source_path
from experiments.p191_person_pair import model


def sentences(split):
    for sid, group in groupby(records(P21 / (split+"-aligned-source.jsonl.gz")), key=lambda r: r["id"]):
        rows = list(group)
        if any((r["document"], r["text"]) != (rows[0]["document"], rows[0]["text"]) for r in rows):
            raise ValueError("Cümle kimliği ya da belge uyuşmuyor " + sid)
        yield sid, rows[0]["document"], rows[0]["text"], rows


def exclusions(plan, focuses):
    target = {normalized(r["text"]) for r in focuses}
    held = set(target)
    blocked = set()
    calib_contents = defaultdict(set)
    dev_contents = set()
    for split in ("calib", "dev"):
        for _, doc, text, _ in sentences(split):
            key = normalized(text)
            held.add(key)
            if split == "calib":
                calib_contents[key].add(doc)
                if key in target:
                    blocked.add(doc)
            else:
                dev_contents.add(key)
    fit, threshold = (set(plan[k+"_documents"]) for k in ("fit", "threshold"))
    for key, docs in calib_contents.items():
        if key in dev_contents or (docs & fit and docs & threshold):
            blocked.update(docs)
    return held, blocked


def learn_given(plan, held):
    excluded = set(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    blocked = set()
    candidates = defaultdict(dict)
    for sent in records(TRAIN):
        doc = sent["document"]
        if doc in excluded:
            raise ValueError("TRAIN belge ayrımı bozuldu")
        tokens = sent["tokens"]
        if normalized(" ".join(t["raw"] for t in tokens)) in held:
            blocked.add(doc)
            continue
        for left, right in zip(tokens, tokens[1:]):
            raw = left["raw"]
            if (right["raw"] not in ("Bey", "Hanım") or not model.title(raw)
                    or left["quality_status"] != "ORIGINAL" or not left["gold"] or left["gold"] != left["original_gold"]):
                continue
            path = source_path(left["gold"])
            if path and path["key"] == model.bare(raw, "PROPN"):
                candidates[raw].setdefault(doc, sent["id"])
    kept = {}
    for raw, observations in sorted(candidates.items()):
        docs = {d:s for d,s in observations.items() if d not in blocked}
        if len(docs) >= 2:
            kept[raw] = docs
    return dict(given=kept, excluded_overlap_documents=sorted(blocked))


def policy(rows):
    enabled, detail = [], {}
    for group in model.GROUPS:
        counts = {role: Counter(r["outcome"] for r in rows if (r["group"], r["role"]) == (group, role))
                  for role in ("fit", "threshold")}
        reason = "ENABLED"
        for role, c in counts.items():
            if sum(c.values()) != c["correct"]:
                reason = role.upper()+"_CONFLICT"
                break
            if not c["correct"]:
                reason = role.upper()+"_NO_WITNESS"
                break
        if reason == "ENABLED":
            enabled.append(group)
        detail[group] = dict(counts=counts, reason=reason)
    return dict(enabled=enabled, groups=detail)


def calibrate(parent, scorer, plan, blocked):
    roles = {d: role for role in ("fit", "threshold") for d in plan[role+"_documents"]}
    ranker = model.Ranker(parent, scorer)
    probe = model.BoundGate(model.Gate(parent.gate, model.GROUPS), scorer_id=scorer.model_id,
                            a1_contract_id=parent.a1_contract_id, model_id="P191-CALIB-probe")
    evidence = {}
    for sid, doc, text, rows in sentences("calib"):
        role = roles[doc]
        if doc in blocked:
            continue
        ctx = context(text)
        observable = signature(ctx)
        if sid in plan["context_by_id"]:
            if observable != plan["context_by_id"][sid]:
                raise ValueError("CALIB cümlesi değişti " + sid)
        elif any(u.kind in MORPH_KINDS for u in ctx.units):
            raise ValueError("CALIB cümle imzası bulunamadı " + sid)
        refs = {r["unit"]:r for r in rows if r["runtime_status"] == "EXACT_MORPH"}
        limits = boundaries(ctx)
        for j, u in enumerate(ctx.units):
            if u.kind not in MORPH_KINDS or not limits[j]["allowed"]:
                continue
            words = ctx.words(u)
            if not scorer.witness(words, u.index):
                continue
            raw = words[u.index]
            native = parent.analyzer.candidates(raw)
            d = ranker.choose(words, u.index, native["paths"], parent.codec)
            if not d or model.MARK not in d:
                continue
            if not probe.decide(raw, d, native["search_complete"], encodable(d["path"], parent.codec))["accepted"]:
                continue
            ref = refs.get(j)
            if ref and (ref["raw"], ref["start"], ref["end"]) != (raw, u.start, u.end):
                raise ValueError("CALIB hedefi hizasız")
            gold = ref["gold_key"] if ref and ref["source_label_resolved"] else None
            outcome = label(d["path"]["key"] == gold, bool(gold)) if ref else "unaligned"
            key = observable, j
            if key in evidence:
                prior = evidence[key]
                if prior["role"] != role:
                    raise ValueError("CALIB tanığı iki bölümde görüldü")
                if prior["reference"] != gold or prior["outcome"] != outcome:
                    prior["outcome"] = "unknown"
                continue
            w = d[model.MARK]
            evidence[key] = dict(id=sid, document=doc, unit=j, text=text, word=raw, role=role,
                                 group=w["group"], witness=w, reference=gold, outcome=outcome)
    rows = list(evidence.values())
    return dict(policy(rows), excluded_documents=sorted(blocked)), rows
