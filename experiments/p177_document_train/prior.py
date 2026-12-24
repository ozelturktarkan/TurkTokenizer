"""Reference class prior estimated exclusively on exact, reachable P21 ranker TRAIN."""
from collections import Counter

from experiments.p162_id_selector.io_guard import atomic_json
from experiments.p172_talep.inputs import META,SOURCE
from experiments.p176_poss_acc_refit import model,data
from experiments.p177_document_train.sources import MAT
from morphology_p21 import source_path
from stable_p21 import digest


def build():
    roles,blocked=data.partitions()
    seen={}
    for r in data.records(META):
        if (r["document"] not in roles["train"] or r["inner_group"]!=0 or
            r["context_signature"] in blocked or r["label_origin"]!="EXACT_WORD" or
            not model.surface(r["raw"]) or not model.scope(r["keys"]) or r["gold_key"] not in r["keys"]):
            continue
        seen[r["id"],r["token"]]=r
    cases={}
    documents=set()
    for s in data.records(SOURCE):
        if s["document"] not in roles["train"]:
            continue
        for i,t in enumerate(s["tokens"]):
            r=seen.get((s["id"],i))
            if (not r or t["quality_status"]!="ORIGINAL" or not t["original_gold"] or t["original_gold"]!=t["gold"]
                or s["document"]!=r["document"] or t["raw"]!=r["raw"] or source_path(t["gold"])["key"]!=r["gold_key"]):
                continue
            doc_hash=(r["context_signature"],r["unit"])
            cases.setdefault(doc_hash,set()).add(r["gold_key"])
            documents.add(r["document"])
    counts=Counter(model.parse(next(iter(keys)))[2][-1][0] for keys in cases.values() if len(keys)==1)
    if set(counts)!=model.ENDINGS:
        raise ValueError("Referans TRAIN'de iki sınıf gerekli")
    result=dict(labels=counts,documents=len(documents),method="original_exact_reachable_same_scope_ranker_TRAIN",
                source_sha256=digest(SOURCE),metadata_sha256=digest(META))
    atomic_json(MAT/"ranker-train-prior.json",result)
    print(result,flush=True)


if __name__=="__main__":
    build()
