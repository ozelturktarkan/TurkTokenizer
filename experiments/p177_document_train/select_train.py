"""Fix corpus size and label prior using TRAIN only, preserving source diversity."""
from collections import Counter,defaultdict
import gzip

from experiments.p176_poss_acc_refit import data,model
from experiments.p177_document_train.sources import compact,window_key


def select(path,catalog,mapped_stats):
    # 1,561 ACC and 5,203 POSS in the original P21 full-pair TRAIN metadata.
    # Keep all scarce examples rather than duplicating them to force this prior.
    ranks=defaultdict(list)
    def bucket(r):
        raw=r[4][r[5]]
        side=model.parse(catalog[raw]["keys"][r[6]])[2][-1][0]
        if r[-1]=="P176_review" or r[-1].startswith(("recipe_","counted_","wiki_explicit")):
            return "fixed",side
        return r[0].partition(":")[0],side
    for r in data.records(path):
        ranks[bucket(r)].append(bytes.fromhex(window_key(r[4],r[5])))
    n=sum(map(len,ranks.values()))
    limit=min(n,550000)
    available=Counter()
    for (_,side),items in ranks.items():
        available[side]+=len(items)
    acc=min(available[model.ACC],max(limit-available[model.POSS],round(limit*1561/6764)))
    quotas={model.ACC:acc,model.POSS:limit-acc}
    keep=set()
    for side,total in quotas.items():
        fixed=ranks["fixed",side]
        keep.update(sorted(fixed)[:total])
        remaining=max(0,total-len(fixed))
        other={src:len(items) for (src,label),items in ranks.items() if label==side and src!="fixed"}
        population=sum(other.values())
        if not population:
            continue
        quotas_src={src:remaining*size//population for src,size in other.items()}
        for src in sorted(other,key=lambda s: (-(remaining*other[s]%population),s))[:remaining-sum(quotas_src.values())]:
            quotas_src[src]+=1
        for src,count in quotas_src.items():
            keep.update(sorted(ranks[src,side])[:count])
    if len(keep)!=limit:
        raise ValueError("TRAIN seçkisinin sayısı uyuşmuyor")
    del ranks
    actual=defaultdict(Counter)
    documents=set()
    with gzip.open(path.with_suffix(".selected"),"wt",encoding="utf8",compresslevel=3) as out:
        for r in data.records(path):
            if bytes.fromhex(window_key(r[4],r[5])) not in keep:
                continue
            _,side=bucket(r)
            actual["labels"][side]+=1
            actual["evidence"][r[-1]]+=1
            actual["sources"][r[0].partition(":")[0] if ":" in r[0] else "P176"]+=1
            documents.add(r[0])
            out.write(compact(r)+"\n")
    path.with_suffix(".selected").replace(path)
    return actual,documents,dict(mapped_stats)
