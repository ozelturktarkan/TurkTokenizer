"""Context abstractions use only forms and coarse types estimated from TRAIN."""
from collections import Counter, defaultdict

from context_p21 import signature, source_view
from morphology_p21 import source_path
from experiments.p180_bulk_admission.run import P25, records, read, save
from experiments.p181_path_support.support import BASE, TRAIN
import json


def coarse(table):
    result = {}
    for raw,votes in table.items():
        if "|" in raw:
            continue
        types = Counter()
        for key,n in votes.items():
            types[json.loads(key)[3]] += n
        pos,n = types.most_common(1)[0]
        if n/sum(types.values()) >= .8:
            result[raw] = pos
    return result


def contexts(words,i,types):
    def kind(j):
        if j < 0 or j >= len(words):
            return "#"
        raw = words[j]
        return types.get(raw) or ("PUNCT:"+raw if not any(c.isalnum() for c in raw) else None)
    left,right = kind(i-1),kind(i+1)
    raw = words[i]
    return [k for k in (f"{raw}|{left}|{right}" if left and right else None,
                         f"{raw}|{left}|" if left else None,f"{raw}||{right}" if right else None) if k]


def build():
    plan = read(P25/"document-plan.json")
    outside = set(plan["context_by_id"].values())
    external = set(plan["dev_documents"]+plan["fit_documents"]+plan["threshold_documents"])
    lex = read(BASE/"train-support.json")["votes"]
    types = coarse(lex)
    store = defaultdict(dict)
    for row in records(TRAIN):
        if row["document"] in external:
            raise ValueError("TRAIN belge ayrımı")
        ctx,_,aligned = source_view(row["tokens"])
        if signature(ctx) in outside:
            continue
        for j,i in aligned.items():
            t = row["tokens"][i]
            if t["raw"] not in lex or t["quality_status"]!="ORIGINAL" or t["gold"]!=t["original_gold"]:
                continue
            p = source_path(t["gold"]) if t["gold"] else None
            if not p or "UNSUPPORTED" in p["key"]:
                continue
            u = ctx.units[j]
            for k in contexts(ctx.words(u),u.index,types):
                entry = store[k].setdefault(p["key"],set())
                entry.add(row["document"])
    unanimous = {}
    for k,groups in store.items():
        if len(groups)==1:
            path,docs = next(iter(groups.items()))
            if len(docs)>=3:
                unanimous[k] = [path,len(docs)]
    save(BASE/"context-support.json",dict(types=types,unanimous=unanimous))


if __name__=="__main__":
    build()
