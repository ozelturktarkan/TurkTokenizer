"""Learn root-independent path preferences on TRAIN, then fit each gate on its own proposals."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby
from math import log

from a23.runtime import BoundGate
from candidates_p21 import encodable
from context_p21 import source_view, signature
from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p180_bulk_admission.run import P21, records, sig, np, minimize, expit
from experiments.p181_path_support.run import context
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import normalized
from experiments.p191_person_pair.calibration import sentences
from experiments.p193_structural import model
from morphology_p21 import source_path
from stable_p21 import digest


def overlap(plan):
    sides = defaultdict(set)
    fit = set(plan["fit_documents"])
    for split in ("calib","dev"):
        for _,doc,text,_ in sentences(split):
            role = ("fit" if doc in fit else "threshold") if split=="calib" else "dev"
            sides[normalized(text)].add(role)
    return set(sides), {k for k,v in sides.items() if len(v)>1}


def train(parent,inv,plan,external,tick):
    prior,totals,cells,stats = Counter(),Counter(),{},Counter()
    excluded = set(plan["dev_documents"]+plan["fit_documents"]+plan["threshold_documents"])
    signatures = set(plan["context_by_id"].values())

    @lru_cache(maxsize=65536)
    def inventory(raw):
        native = parent.analyzer.candidates(raw)
        if native["search_complete"] and model.scope(raw,native["paths"]):
            return frozenset(p["key"] for p in native["paths"] if encodable(p,parent.codec))
        return frozenset()

    @lru_cache(maxsize=65536)
    def canonical(gold):
        p = source_path(gold)
        return p["key"] if p else None

    for n,row in enumerate(records(TRAIN),1):
        doc,toks = row["document"],row["tokens"]
        if doc in excluded:
            raise ValueError("TRAIN belge örtüşmesi "+doc)
        ctx,_,aligned = source_view(toks)
        if normalized(ctx.text) in external or signature(ctx) in signatures:
            stats["excluded_texts"]+=1
            continue
        for j,t in aligned.items():
            token,u = toks[t],ctx.units[j]
            raw,gold = token["raw"],token["gold"]
            if (not raw.isalpha() or not raw.islower() or token["quality_status"]!="ORIGINAL"
                    or not gold or gold!=token["original_gold"] or gold not in token["candidates"]):
                continue
            key = canonical(gold)
            if not key or model.proper(key) or key not in inventory(raw):
                continue
            form,root = model.shape(key),model.parse(key)[0]
            prior[form]+=1
            for g in inv.context(ctx.words(u),u.index):
                totals[g]+=1
                cell = cells.setdefault((g,form),[0,set(),set()])
                cell[0]+=1
                if len(cell[1])<2:
                    cell[1].add(doc)
                if len(cell[2])<3:
                    cell[2].add(root)
        if n%10000==0:
            tick(f"TRAIN {n} cümle")
    table = defaultdict(dict)
    total = sum(prior.values())
    if not total:
        raise ValueError("P193 temiz TRAIN yolu bulunamadı")
    for (g,form),(count,docs,roots) in cells.items():
        if len(docs)<2 or len(roots)<3:
            continue
        base = prior[form]/total
        rate = (count+12*base)/(totals[g]+12)
        table[g][form] = max(-3.,min(3.,log(rate/base)))
    stats.update(tokens=total, shape_count=len(prior), kept_cells=sum(map(len,table.values())))
    return dict(weights=table, stats=stats)


def fit_weights(rows):
    data = [r for r in rows if r["outcome"] in ("correct","wrong")]
    if len({r["outcome"] for r in data})!=2:
        return None
    x = np.asarray([r["x"] for r in data],dtype=float)
    y = np.asarray([r["outcome"]=="correct" for r in data],dtype=float)
    def objective(w):
        z = x@w
        return np.mean(np.logaddexp(0.,z)-y*z)+.002*(w@w), x.T@(expit(z)-y)/len(y)+.004*w
    result = minimize(objective,np.zeros(x.shape[1]),jac=True,method="L-BFGS-B")
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError("P193 A2 katsayıları öğrenilemedi")
    return result.x.tolist()


def threshold(rows,weights):
    if weights is None:
        return None,0
    order = sorted(rows,key=lambda r:model.logit(r["x"],weights),reverse=True)
    docs,roots,count,accepted,cut = set(),set(),0,0,None
    for z,group in groupby(order,key=lambda r:model.logit(r["x"],weights)):
        tied = list(group)
        if any(r["outcome"]!="correct" for r in tied):
            break
        docs.update(r["document"] for r in tied)
        roots.update(r["root"] for r in tied)
        count+=len(tied)
        if len(docs)>=2 and len(roots)>=2:
            cut,accepted = z,count
    return cut,accepted


class Eligible:
    def decide(self,*args):
        return dict(accepted=True,reason="eligible")


def calibrate(parent,scorers,plan,blocked,out,tick):
    ranks = {a:model.Ranker(parent,s,a) for a,s in scorers.items()}
    groups = {a:[] for a in ranks}
    probes = {a:BoundGate(Eligible(),scorer_id=s.model_id,a1_contract_id=parent.a1_contract_id,
                          model_id="P193-probe-"+a) for a,s in scorers.items()}
    roles = {doc:role for role in ("fit","threshold") for doc in plan[role+"_documents"]}
    seen=set()
    for n,r in enumerate(records(P21/"calib-aligned-units.jsonl.gz"),1):
        if n%10000==0:
            tick(f"CALIB {n} birim")
        text,j,raw = r["text"],r["unit"],r["raw"]
        if sig(text)!=plan["context_by_id"][r["id"]]:
            raise ValueError("CALIB imzası")
        role=roles[r["document"]]
        if normalized(text) in blocked or not r["boundary"]["allowed"] or not r["search_complete"]:
            continue
        if not raw.isalpha() or not raw.islower():
            continue
        native=parent.analyzer.candidates(raw)
        if not model.scope(raw,native["paths"]):
            continue
        ctx=context(text)
        u=ctx.units[j]
        words=ctx.words(u)
        if (words[u.index],u.start,u.end,native["search_complete"])!=(raw,r["start"],r["end"],True):
            raise ValueError("CALIB canlı bağlamı uyuşmuyor")
        original=parent.ranker.choose(words,u.index,native["paths"],parent.codec)
        verdict=parent.gate.decide(raw,original,True,bool(original and encodable(original["path"],parent.codec)))
        if verdict["reason"]!="P180_BPE":
            continue
        # Repeated examples count only once per role. Different references stay observable as conflicts.
        locator=(role,text,j,r["source_alignment"],r["source_label_resolved"],r["gold_key"])
        if locator in seen:
            continue
        seen.add(locator)
        for arm,ranker in ranks.items():
            d=ranker.update(words,u.index,native["paths"],parent.codec,original,verdict,True)
            if not d or model.MARK not in d or not probes[arm].decide(raw,d,True,encodable(d["path"],parent.codec))["accepted"]:
                continue
            key=d["path"]["key"]
            if role=="fit" and model.proper(r["gold_key"]):
                continue
            exact=r["source_alignment"]=="EXACT_WORD"
            outcome=("correct" if key==r["gold_key"] else "wrong") if exact and r["source_label_resolved"] else "unknown"
            groups[arm].append(dict(document=r["document"],id=r["id"],unit=j,role=role,root=model.parse(key)[0],
                               x=d[model.MARK]["x"],outcome=outcome,selected=key,reference=r["gold_key"]))
    gates={}
    for arm,rows in groups.items():
        fit=[r for r in rows if r["role"]=="fit"]
        held=[r for r in rows if r["role"]=="threshold"]
        w=fit_weights(fit)
        cut,count=threshold(held,w)
        gates[arm]=dict(arm=arm, a1=parent.a1_contract_id,a3=scorers[arm].model_id,parent=parent.gate.model_id,
                        code=digest(model.BASE/"model.py"),fit_code=digest(model.BASE/"learn.py"),
                        weights=w or [],cut=cut,threshold_accepts=count,fit=Counter(r["outcome"] for r in fit),
                        threshold=Counter(r["outcome"] for r in held))
    atomic_json(out/"calibration.json",groups)
    atomic_json(out/"gates.json",gates)
    return gates
