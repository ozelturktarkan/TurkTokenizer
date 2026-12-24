"""Learn the full-path gate on document-disjoint CALIB proposals before opening DEV."""
from collections import Counter
from itertools import groupby, product

from a23.runtime import BoundGate
from candidates_p21 import encodable
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, records, sig
from experiments.p181_path_support.run import context
from experiments.p182_object_scope.training import normalized
from experiments.p193_structural.learn import Eligible, overlap
from experiments.p196_participle_root import model


def all_buckets():
    return ["/".join(parts) for parts in product(model.FRAMES,model.CHAINS.values(),("single","competing"))]


def fit_rule(rows):
    fit = [r for r in rows if r["role"]=="fit"]
    held = [r for r in rows if r["role"]=="threshold"]
    candidate = None
    for z,tied in groupby(sorted(fit,key=lambda r:-r["strength"]),key=lambda r:r["strength"]):
        if z<=0 or any(r["outcome"]!="correct" for r in tied):
            break
        candidate=z
    witnesses = [r for r in held if candidate is not None and r["strength"]>=candidate]
    docs = {r["document"] for r in witnesses}
    if not fit:
        state = "no_fit_examples"
    elif candidate is None:
        state = "no_safe_fit_cut"
    elif any(r["outcome"]!="correct" for r in witnesses):
        state = "held_conflict"
    elif len(docs)<2:
        state = "insufficient_held_documents"
    else:
        state = "open"
    return dict(state=state,cut=candidate if state=="open" else None,fit_cut=candidate,
                fit=Counter(r["outcome"] for r in fit),held=Counter(r["outcome"] for r in held),
                witnesses=Counter(r["outcome"] for r in witnesses),witness_docs=sorted(docs))


def calibrate(parent,scorer,plan,out,tick):
    ranker=model.Ranker(parent,scorer)
    probe=BoundGate(Eligible(),a1_contract_id=parent.a1_contract_id,scorer_id=scorer.model_id,model_id="P196-probe")
    _,blocked=overlap(plan)
    roles={doc:role for role in ("fit","threshold") for doc in plan[role+"_documents"]}
    groups={k:[] for k in all_buckets()}
    seen=set()
    funnel=Counter()
    for r in records(P21/"calib-aligned-units.jsonl.gz"):
        raw,text,j=r["raw"],r["text"],r["unit"]
        if not model.plural_word(raw):
            continue
        role=roles[r["document"]]
        if sig(text)!=plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB bağlam imzası farklı")
        funnel[role+"_surface"]+=1
        if not r["boundary"]["allowed"] or not r["search_complete"] or normalized(text) in blocked:
            continue
        native=parent.analyzer.candidates(raw)
        ctx=context(text)
        u=ctx.units[j]
        words=ctx.words(u)
        if (words[u.index],u.start,u.end,native["search_complete"])!=(raw,r["start"],r["end"],True):
            raise ValueError("CALIB sözcük hizası uyuşmuyor")
        old,d=ranker.pair(words,u.index,native["paths"],parent.codec)
        if not d or model.MARK not in d:
            continue
        if not probe.decide(raw,d,True,encodable(d["path"],parent.codec))["accepted"]:
            continue
        gold=r["gold_key"]
        exact=r["source_alignment"]=="EXACT_WORD" and r["source_label_resolved"]
        loc=role,normalized(text),u.start,u.end,exact,gold
        if loc in seen:
            continue
        seen.add(loc)
        w=d[model.MARK]
        outcome=("correct" if w["key"]==gold else "wrong") if exact else "unknown"
        groups[model.bucket(w)].append(dict(role=role,id=r["id"],document=r["document"],unit=j,raw=raw,
                before=old["path"]["key"],proof=w,strength=model.strength(w),reference=gold,outcome=outcome))
        funnel[role+"_proposal"]+=1
    rules={k:fit_rule(rows) for k,rows in groups.items()}
    cfg=dict(model.identity(parent,scorer),rules=rules)
    atomic_json(out/"calibration.json",dict(groups=groups,funnel=funnel,overlap_texts=len(blocked)))
    atomic_json(out/"gate.json",cfg)
    tick("A2 donduruldu. Uyum ve eşik önerileri "+str(dict(funnel)))
    return cfg
