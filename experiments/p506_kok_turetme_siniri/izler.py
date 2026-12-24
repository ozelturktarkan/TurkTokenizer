"""Yalnız 91 ham adres, 423 yerel madde sorgusu ve P21 adayları."""
from collections import defaultdict
import gzip
import json
from .hazirla import HERE,PREV,FIRST,RUN,A1,TRAIN,read,require
from .dosya import save
from .bag import dictionary,shape,cues,key,features
from .ad import nominal,spellings


def scan(out,lock,tick):
    import bootstrap
    from typed_candidates_p21 import Analyzer
    require(lock["a1_contract_id"]==A1,"P21")
    plan=read(HERE/"hedefler.json")
    wanted=defaultdict(list)
    for addr in plan["samples"]:
        sid,j=addr.split("/")
        wanted[sid].append(int(j))
    entries={r["query"]:r for r in read(FIRST)["entries"]}
    entries.update(read(RUN/"tdk.json")["answers"])
    for item in read(PREV/"inceleme.json")["entries"]:
        entries[item["query"]]=item
    require(len(entries)==423,"Önbellek")
    index=dictionary(entries.values())
    engine=Analyzer()
    memo={}
    def probe(word):
        if word not in memo:
            item=engine.candidates(word)
            require(item["raw"]==word,"P21 yüzeyi")
            memo[word]=dict(complete=bool(item["search_complete"]),nodes=shape(word,item["paths"],index))
        return memo[word]
    seen=set()
    records={}
    with gzip.open(TRAIN,"rb") as src,gzip.open(out/"izler.jsonl.gz","wt",encoding="utf8") as dst:
        for line in src:
            doc=json.loads(line)
            sid=doc["id"]
            if sid not in wanted:
                continue
            words=[t["raw"] for t in doc["tokens"]]
            for i in wanted.pop(sid):
                raw=words[i]
                addr=f"{sid}/{i}"
                require(addr not in seen and raw==plan["samples"][addr],addr)
                seen.add(addr)
                item=probe(raw)
                nodes=item["nodes"]
                left=words[i-1] if i else ""
                right=words[i+1] if i+1<len(words) else ""
                left_keys=[]
                if left.isalpha() and any("TAM_IMP" in features(k) for k in nodes):
                    left_keys=sorted(probe(left)["nodes"])
                if raw not in records:
                    paths=nominal(raw,index)
                    variants={}
                    if not nodes:
                        for form in spellings(raw,paths):
                            v=probe(form)
                            variants[form]=dict(complete=v["complete"],keys=sorted(v["nodes"]))
                    records[raw]=dict(**item,nominal=paths,variants=variants)
                dst.write(key(dict(address=addr,raw=raw,left=left,right=right,left_keys=left_keys,
                                   cues=cues(left,right,nodes,left_keys)))+"\n")
                if len(seen)%20==0 or len(seen)==len(plan["samples"]):
                    tick(f"Fiziksel yollar ve yakın bağlam · {len(seen)}/91 konum")
            if not wanted:
                break
    require(not wanted and seen==set(plan["samples"]) and len(records)==71,"Konumlar")
    lex=[dict(root=w,pos=t,ids=sorted({i for i,_ in vals}),flags=sorted({f for _,f in vals}))
         for (w,t),vals in sorted(index.items())]
    save(out/"girdiler.json",dict(forms=records,probes=len(memo),lexicon=lex,queries=len(entries),applied=False))
