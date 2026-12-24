"""Learn the two recurrent construction contrasts from TRAIN, with no DEV labels."""
from collections import Counter, defaultdict
from functools import lru_cache
import json

from context_p21 import source_view, signature
from morphology_p21 import source_path
from path_ranker_p21 import lower
from experiments.p181_path_support.run import P25, expit, minimize, np, read, records, save
from experiments.p181_path_support.support import BASE, TRAIN
from scipy.sparse import csr_matrix

OUT = BASE/"islev"


@lru_cache(maxsize=32768)
def pair(key):
    if not key:
        return None
    root,pos,events,end = json.loads(key)
    if pos in ("DET","PRON") and not events and end==pos:
        family = "isaret"
        positive = pos=="PRON"
        other = "DET" if positive else "PRON"
        opposite = [root,other,[],other]
    elif (pos=="VERB" and end in ("ADJ","NOUN") and events and events[0]==["PART_DIK",end]
          and all(ev.startswith("POSS_") for ev,_ in events[1:])):
        family = "dik"
        positive = end=="ADJ"
        other = "NOUN" if positive else "ADJ"
        opposite = [root,pos,[["PART_DIK",other],*events[1:]],other]
    else:
        return None
    return family,positive,json.dumps(opposite,ensure_ascii=False,separators=(",",":"))


def signals(words,i,types,family):
    result = ["bias"]
    pos = []
    for shift in (-2,-1,1,2):
        j = i+shift
        raw = words[j] if 0<=j<len(words) else "#"
        w = lower(raw)
        tag = types.get(raw) or types.get(w) or ("?" if raw.isalpha() else w)
        slot = str(shift)
        result.extend((slot+"p"+tag,slot+"w"+w,slot+"s"+w[-3:]))
        pos.append(tag)
    result.extend(("next="+pos[2]+"/"+pos[3],"around="+pos[1]+"/"+pos[2],"title="+str(words[i].istitle())))
    if family=="isaret":
        result.append("root="+lower(words[i]))
    return result


def train():
    plan = read(P25/"document-plan.json")
    outside = set(plan["context_by_id"].values())
    excluded = set(plan["dev_documents"]+plan["fit_documents"]+plan["threshold_documents"])
    types = read(BASE/"context-support.json")["types"]
    table = read(BASE/"train-support.json")["votes"]
    pron_roots = defaultdict(set)
    for raw,paths in table.items():
        if "|" not in raw:
            for key in paths:
                spec = pair(key)
                if spec and spec[0]=="isaret":
                    pron_roots[json.loads(key)[0]].add(spec[1])
    roots = {r for r,v in pron_roots.items() if len(v)==2}
    corpus = defaultdict(list)
    for s in records(TRAIN):
        if s["document"] in excluded:
            raise ValueError("TRAIN belge ayrımı")
        ctx,_,aligned = source_view(s["tokens"])
        if signature(ctx) in outside:
            continue
        for j,i in aligned.items():
            t = s["tokens"][i]
            if t["quality_status"]!="ORIGINAL" or not t["gold"] or t["gold"]!=t["original_gold"]:
                continue
            gold = source_path(t["gold"])
            spec = pair(gold["key"]) if gold else None
            if not spec or (spec[0]=="isaret" and gold["root"] not in roots):
                continue
            unit = ctx.units[j]
            corpus[spec[0]].append((s["document"],signals(ctx.words(unit),unit.index,types,spec[0]),spec[1]))
    models = {}
    for fam,rows in corpus.items():
        counts = Counter(k for _,features,_ in rows for k in features)
        index = {k:i for i,k in enumerate(sorted(k for k,n in counts.items() if n>=3))}
        idx,cols,ys = [],[],[]
        docs = Counter(doc for doc,_,_ in rows)
        for j,(_,features,y) in enumerate(rows):
            for k in features:
                if k in index:
                    idx.append(j)
                    cols.append(index[k])
            ys.append(y)
        x = csr_matrix((np.ones(len(idx)),(idx,cols)),shape=(len(rows),len(index)))
        y = np.asarray(ys,dtype=float)
        # Downweight documents with many repeated occurrences of the construction.
        weights = np.asarray([1/np.sqrt(docs[d]) for d,_,_ in rows])
        weights *= len(rows)/weights.sum()
        def objective(w):
            z = x@w
            return (np.sum(weights*(np.logaddexp(0.,z)-y*z))+.5*(w@w),
                    x.T@(weights*(expit(z)-y))+w)
        fit = minimize(objective,np.zeros(len(index)),jac=True,method="L-BFGS-B",options={"maxiter":400})
        if not fit.success:
            raise ValueError(fit.message)
        models[fam] = dict(weights={k:float(fit.x[j]) for k,j in index.items()},docs=len(docs),rows=len(rows))
    OUT.mkdir(exist_ok=True)
    save(OUT/"train.json",dict(models=models,roots=sorted(roots)))


if __name__=="__main__":
    train()
