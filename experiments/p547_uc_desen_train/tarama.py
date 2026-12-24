"""P542 konumlarını ham TRAIN ve P21 adaylarıyla eşleştir. P435 referanslarını açma."""
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import islice
import gzip
import json
from .hazirla import (HERE,P545,OLD,HIST,TRAIN,PARENT,DELTA,PARTS,read,save,stream,digest,require)
from .bag import Word,path,decide,restrict,possible,context,compare,final
from experiments.p546_ortak_baglam.tarama import batches


@lru_cache(maxsize=75000)
def stamp(keys):
    return sha256(json.dumps(keys,ensure_ascii=False).encode()).hexdigest()


def cache_data(tick):
    cache={}
    for f,name,n in [(PARENT,"parent",66417),(DELTA,"delta",6061)]:
        seen=set()
        changed=0
        for r in stream(f):
            raw=r["raw"]
            require(raw not in seen and type(r["search_complete"])==bool,raw)
            seen.add(raw)
            if f==DELTA and raw not in cache:
                continue
            cache[raw]=(r["search_complete"],tuple(sorted({p["key"]for p in r["paths"]})))
            changed+=1
        require(len(seen)==n and (f!=DELTA or changed==5331),name+" önbellek")
        tick(f"{name} · {n} kayıt")
    return cache


def resolver(engine,cache):
    @lru_cache(maxsize=32000)
    def word(surface):
        row=cache.get(surface)
        if row is None:
            data=engine.candidates(surface)
            done=data["search_complete"]
            keys=tuple(sorted({p["key"] for p in data["paths"]}))
        else:
            done,keys=row
        return Word(surface,tuple(path(k) for k in keys) if done else (),done)
    return word


def choose(scorer,words,i,keys):
    if len(keys)==1:
        return keys[0]
    batch=scorer.score(words,i,keys)
    batch.validate(len(keys))
    return min(zip(batch.total,keys),key=lambda x:(-x[0],x[1]))[1]


def realize(rt,surface,keys,base):
    from candidates_p21 import encodable,encode_path
    native=rt.analyzer.candidates(surface)
    paths=native["paths"]
    if not native["search_complete"] or {p["key"]for p in paths}!=set(keys):
        return None,None
    pools=defaultdict(set)
    preferred=[]
    for p in paths:
        if encodable(p,rt.codec):
            seq=tuple(int(t)for t in encode_path(p,rt.codec,surface))
            pools[p["key"]].add(seq)
            if p["key"]==base:
                preferred.append((json.dumps(p["parts"],sort_keys=True,ensure_ascii=False),seq))
    original=list(max(preferred,key=lambda x:x[0])[1]) if preferred else None
    return {k:[list(v)for v in sorted(vs)]for k,vs in pools.items()},original


def train_sentence(rt,cache,resolve,doc,trace):
    from context_p21 import signature,source_view
    sid,document,sig,marks=trace
    tokens=[dict(raw=t["raw"])for t in doc["tokens"]]
    ctx,bounds,by=source_view(tokens)
    require(doc["id"]==sid and doc["document"]==document and signature(ctx)==sig and
            len(tokens)==len(marks),sid+" P542 hizası")
    around=context(ctx,resolve)
    records=[]
    for i,mark in enumerate(marks):
        if isinstance(mark,str):
            continue
        surface=tokens[i]["raw"]
        j=bounds[i][2]
        u=ctx.units[j]
        words=tuple(ctx.words(u))
        done,keys=cache[surface]
        require(by[j]==i and done and keys and words[u.index]==surface and
                mark[2]==len(keys) and mark[4]==stamp(keys),f"{sid}/{i} aday sırası")
        base=choose(rt.scorer,words,u.index,keys)
        detail=None
        if len(keys)>1 and possible(base):
            left,right=around(u)
            d=compare(surface,left,right,base,keys)
            if d["kind"]:
                enc,original=realize(rt,surface,keys,base)
                detail=final(d,enc or {},original)
                if enc is None:
                    detail["reason"]="pool_drift"
                detail["variants"]={x["key"]:enc.get(x["key"],[]) if enc else [] for x in d["links"]}
        records.append([i,base,detail])
    return [sid,document,records]


def commit_part(out,name,tag,first,last,count):
    save(out/(name+".json"),dict(preparation=tag,sha256=digest(out/name),start=first,end=last,n=count))


def check_part(out,name,tag,first,last):
    p=read(out/(name+".json"))
    require(p["preparation"]==tag and p["start"]==first and p["end"]==last and
            p["sha256"]==digest(out/name),name+" ara kayıt")
    return p["n"]


def scan_train(out,rt,cache,tag,tick):
    resolve=resolver(rt.analyzer,cache)
    data=zip(stream(TRAIN),stream(HIST/"izler.jsonl.gz"),strict=True)
    total=0
    for j,name in enumerate(PARTS):
        start=j*5000+1
        end=min(27512,start+4999)
        block=islice(data,end-start+1)
        if (out/(name+".json")).is_file():
            total+=check_part(out,name,tag,start,end)
            require(sum(1 for _ in block)==end-start+1,name+" atlama")
            tick(f"TRAIN · {end} cümle · doğrulanan {total} konum")
            continue
        n=count=0
        with gzip.open(out/name,"wt",encoding="utf8",compresslevel=2,newline="\n") as dest:
            for n,(doc,trace) in enumerate(block,start):
                record=train_sentence(rt,cache,resolve,doc,trace)
                dest.write(json.dumps(record,ensure_ascii=False,separators=(",",":"))+"\n")
                count+=len(record[2])
                if n%1000==0 or n==end:
                    tick(f"TRAIN · {n}/27512 cümle · {total+count}/295907 konum")
        require(n==end,name+" cümle sayısı")
        commit_part(out,name,tag,start,end,count)
        total+=count
    require(next(data,None) is None and total==295907,"TRAIN toplamı")


def panel(out,rt,tick):
    from context_p21 import prepare_text,MORPH_KINDS
    from .tani import describe
    data=read(OLD/"girdiler.json")
    stored=read(P545/"p185.json")
    require(data.keys()==stored.keys() and len(data)==515,"Panel girdileri")
    resolve=resolver(rt.analyzer,{})
    records={}
    for n,(text,group) in enumerate(batches(data),1):
        ctx=prepare_text(text)
        units={(u.start,u.end):u for u in ctx.units if u.kind in MORPH_KINDS}
        around=context(ctx,resolve)
        for w in group:
            k=w["address"]
            rec=stored[k]
            u=units[w["start"],w["end"]]
            left,right=around(u)
            enc={c["key"]:c["ids"] for c in rec["candidates"]}
            base=rec["chosen"]
            require(base==choose(rt.scorer,tuple(ctx.words(u)),u.index,tuple(sorted(enc))),k+" P185 A3")
            d=decide(w["raw"],left,right,base,tuple(enc))
            subset=final(restrict(d),enc,rec["ids"])
            # Tanı tüm konumlarda karar kapandıktan sonra üretilir. Karar işlevi adres görmez.
            records[k]=dict(decision=subset,diagnostic=describe(w["raw"],left,right,d,ctx,u))
        if n%100==0 or n==422:
            tick(f"Panel · {n}/422 cümle · {len(records)}/515 konum")
    require(records.keys()==stored.keys(),"515 adres")
    save(out/"panel.json",records)


def verify_trace(out,tag):
    rc=read(out/"oneri_makbuzu.json")
    require(rc["preparation"]==tag and rc["n"]==295907 and rc["panel"]==515 and
            rc["outputs"]=={k:digest(out/k) for k in (*PARTS,"panel.json")}
            and rc["models"]==read(HERE/"plan.json")["models"],"P547 öneri makbuzu")


def scan(out,tag,tick,lock):
    if (out/"oneri_makbuzu.json").is_file():
        verify_trace(out,tag)
        tick("Kapanmış TRAIN ve panel önerileri doğrulandı")
        return
    from experiments.p185_plural_owner.model import tokenizer
    model=tokenizer()
    models=dict(a1=model.a1_contract_id,a3=model.scorer.model_id,a2=model.gate.model_id)
    require(models==read(HERE/"plan.json")["models"] and models["a1"]==lock["a1_contract_id"]
            and model.gate.scorer_id==models["a3"],"P185 kimlikleri")
    cache=cache_data(tick)
    scan_train(out,model,cache,tag,tick)
    panel(out,model,tick)
    save(out/"oneri_makbuzu.json",dict(phase="P547",preparation=tag,models=models,n=295907,panel=515,
         outputs={k:digest(out/k)for k in (*PARTS,"panel.json")}))
    verify_trace(out,tag)
