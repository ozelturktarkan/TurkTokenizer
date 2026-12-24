"""Yalnız ham sözcükler, P21 aday önbelleği ve sabit kontrol adresleri."""
import gzip
import json
from collections import Counter
from a23.runtime import checked_ranker
from context_p21 import source_view,signature
from boundary_p21 import boundaries
from experiments.p424_train_kapsam.tarama import load_cache
from .girdi import Probe,NAMES
from .hazirla import HERE,TRAIN,OBS,read,require,stream
from .dosya import save

def visible(adapter,probe,plan,u,keys):
    # P21 choose sırasıyla tekilleştirilmiş, sıralanmış anahtarlar. Seçim yapılmaz.
    probe.result=None
    adapter.score(plan.words(u),u.index,[{"key":k} for k in keys])
    require(probe.result is not None,"A3 gözlemcisi")
    return probe.result

def scan(out,lock,tick):
    from .hazirla import A1
    require(lock["a1_contract_id"]==A1,"P21")
    goal=read(HERE/"hedefler.json")
    held=set(read(OBS.parent.parent/"hedefler.json")["excluded"])
    cache,sizes=load_cache(goal["train"],tick)
    probe=Probe()
    adapter=checked_ranker(probe)
    counts=Counter()
    seen=set()
    with gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",compresslevel=2) as fp:
        for n,item in enumerate(stream(TRAIN),1):
            sid=item["id"]
            require(sid not in seen,sid)
            seen.add(sid)
            raw=[t["raw"] for t in item["tokens"]]
            plan,bounds,mapping=source_view([dict(raw=w) for w in raw])
            edges=boundaries(plan)
            values=[]
            for i,w in enumerate(raw):
                j=bounds[i][2]
                if f"{sid}/{i}" in held:
                    v="kontrol"
                elif j is None:
                    v="eşlenmedi"
                elif j not in mapping:
                    v="sözcük dışı"
                elif not edges[j]["allowed"]:
                    v="sınır"
                elif w not in cache:
                    v="önbellek yok"
                elif not cache[w]["search_complete"]:
                    v="arama yarım"
                elif not cache[w]["candidate_keys"]:
                    v="aday yok"
                else:
                    u=plan.units[j]
                    require(mapping[j]==i and plan.words(u)[u.index]==w,sid)
                    v=visible(adapter,probe,plan,u,cache[w]["candidate_keys"])
                counts[v if isinstance(v,str) else "uygun"]+=1
                values.append(v)
            fp.write(json.dumps([sid,item["document"],signature(plan),values],ensure_ascii=False)+"\n")
            if n%5000==0 or n==goal["train"]["sentences"]:
                tick(f"A3 girişleri · {n} cümle · {counts['uygun']} konum")
    require(len(seen)==27512 and sum(counts.values())==364498 and counts["uygun"]==295907
            and counts["kontrol"]==len(held)==55,"A3 kapsamı")
    save(out/"girdiler.json",dict(sentences=len(seen),counts=counts,cache=sizes,flags=NAMES,
        fields=["surface","conditional","length","varied","key_sha256"],model_scored=False))
