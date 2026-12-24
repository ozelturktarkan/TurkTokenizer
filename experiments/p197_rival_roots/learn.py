"""Fit the P197 gate on changed roots only, using full canonical and physical targets."""
from collections import Counter
from itertools import groupby

from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, records, sig
from experiments.p181_path_support.run import context
from experiments.p182_object_scope.training import normalized
from experiments.p193_structural.learn import Eligible, overlap
from experiments.p197_rival_roots import model


def fit_rule(rows):
    fit=[r for r in rows if r["role"]=="fit"]
    held=[r for r in rows if r["role"]=="threshold"]
    limit=None
    for z,tied in groupby(sorted(fit,key=lambda r:r["deficit"]),key=lambda r:r["deficit"]):
        if any(r["outcome"]!="correct" for r in tied):
            break
        limit=z
    hits=[r for r in held if limit is not None and r["deficit"]<=limit]
    docs={r["document"] for r in hits}
    if limit is None:
        state="no_fit_examples" if not fit else "unsafe_fit"
    elif any(r["outcome"]!="correct" for r in hits):
        state="held_conflict"
    elif len(docs)<2:
        state="insufficient_held_documents"
    else:
        state="open"
    return dict(state=state,fit_limit=limit,max_deficit=limit if state=="open" else None,
                fit=Counter(r["outcome"] for r in fit),held=Counter(r["outcome"] for r in held),
                held_hits=Counter(r["outcome"] for r in hits),witness_docs=sorted(docs))


def calibrate(parent,scorer,plan,out,tick):
    roles={d:k for k in ("fit","threshold") for d in plan[k+"_documents"]}
    groups={f"{source}/{mode}":[] for source in model.SOURCES for mode in ("one_id_path","many_id_paths")}
    ranker=model.Ranker(parent,scorer)
    eligibility=BoundGate(Eligible(),scorer_id=scorer.model_id,a1_contract_id=parent.a1_contract_id,
                          model_id="P197-eligibility")
    _,blocked=overlap(plan)
    seen=set()
    counts=Counter()
    for n,r in enumerate(records(P21/"calib-aligned-units.jsonl.gz"),1):
        if n%10000==0:
            tick(f"CALIB {n} birim")
        raw,text,j=r["raw"],r["text"],r["unit"]
        if sig(text)!=plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlam imzası farklı")
        role=roles[r["document"]]
        if not r["boundary"]["allowed"] or not r["search_complete"] or normalized(text) in blocked:
            continue
        if scorer.name(raw):
            counts[role+"_name"]+=1
            continue
        native=parent.analyzer.candidates(raw)
        if not native["search_complete"]:
            raise ValueError("CALIB aday araması farklı")
        ctx=context(text)
        u=ctx.units[j]
        words=ctx.words(u)
        if (words[u.index],u.start,u.end)!=(raw,r["start"],r["end"]):
            raise ValueError("CALIB hizası farklı")
        _,d=ranker.pair(words,u.index,native["paths"],parent.codec)
        if not d or model.MARK not in d or not eligibility.decide(raw,d,True,encodable(d["path"],parent.codec))["accepted"]:
            continue
        w=d[model.MARK]
        gold=r["gold_key"]
        exact=r["source_alignment"]=="EXACT_WORD" and r["source_label_resolved"]
        loc=role,normalized(text),u.start,u.end,exact,gold
        if loc in seen:
            continue
        seen.add(loc)
        ids=scorer.inventory(raw).get(gold)
        full=exact and w["key"]==gold and w["ids"]==ids
        outcome=("correct" if full else "wrong") if exact else "unknown"
        groups[model.bucket(w)].append(dict(role=role,id=r["id"],unit=j,document=r["document"],word=raw,
                    selected=w["key"],reference=gold,selected_ids=w["ids"],reference_ids=ids,
                    deficit=w["deficit"],outcome=outcome,source=w["source"]))
        counts[role+"_proposals"]+=1
    cfg=dict(model.identity(parent,scorer),rules={k:fit_rule(rs) for k,rs in groups.items()})
    atomic_json(out/"calibration.json",dict(groups=groups,counts=counts,excluded_cross_split_texts=len(blocked)))
    atomic_json(out/"gate.json",cfg)
    return cfg
