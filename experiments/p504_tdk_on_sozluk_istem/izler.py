"""Ham TRAIN ve P501 uygunluk kaydı. P503 ve P435 ölçümde açılır."""
import gzip
import json
from context_p21 import source_view,signature
from experiments.p424_train_kapsam.tarama import load_cache
from experiments.p501_isaret_erisimi.bag import adjacent
from .bag import inspect,profile
from .dosya import save
from .hazirla import read,lines,require,TRAIN,P501_TRACE,A1,HERE


def scan(out,lock,tick):
    goal=read(HERE/"hedefler.json")
    require(lock["a1_contract_id"]==A1,"P21")
    controls=set(goal["excluded"])
    train=goal["train"]
    verbs=read(HERE/"tdk.json")["verbs"]
    profiles={row["stem"]:profile(row) for row in verbs}
    cache,sizes=load_cache(train,tick)
    held=set()
    tokens=eligible=pairs=observed=0
    with gzip.open(TRAIN,"rb") as source,gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8",compresslevel=3) as dest:
        for n,(line,ref) in enumerate(zip(source,lines(P501_TRACE),strict=True),1):
            item=json.loads(line)
            sid=item["id"]
            raw=[t["raw"] for t in item["tokens"]]
            plan,bounds,mapping=source_view([{"raw":w} for w in raw])
            require(sid==ref["sid"] and item["document"]==ref["document"] and
                    signature(plan)==ref["signature"],sid)
            records=[]
            previous=None
            for i,(word,mark) in enumerate(zip(raw,ref["positions"],strict=True)):
                tokens+=1
                addr=f"{sid}/{i}"
                if addr in controls:
                    held.add(addr)
                if not isinstance(mark,list) or addr in controls:
                    previous=None
                    continue
                eligible+=1
                j=bounds[i][2]
                entry=cache[word]
                keys=entry["candidate_keys"]
                require(j is not None and mapping[j]==i and keys and entry["search_complete"],addr)
                if previous is not None and adjacent(plan,previous[0],j):
                    pairs+=1
                    left=previous[1]
                    link=inspect(left,keys,profiles)
                    if link:
                        records.append(dict(i=i-1,left=raw[i-1],right=word,keys=left,verbs=keys,**link))
                previous=(j,keys)
            observed+=len(records)
            dest.write(json.dumps(dict(sid=sid,doc=item["document"],signature=ref["signature"],
                     size=len(raw),records=records),ensure_ascii=False,separators=(",",":"))+"\n")
            if n%5000==0 or n==train["sentences"]:
                dest.flush()
                tick(f"İstem taraması · {n}/{train['sentences']} cümle · {observed} komşu çifti")
    require(n==train["sentences"] and tokens==train["tokens"] and held==controls,"TRAIN kapsamı")
    save(out/"girdiler.json",dict(sentences=n,tokens=tokens,eligible=eligible,pairs=pairs,observed=observed,
         cache=sizes,profiles=profiles,held=sorted(held),model_scored=False,applied=False))
