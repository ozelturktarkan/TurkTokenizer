"""Kararları referans ve hedef gruplarından önce kapat."""
import gzip
from context_p21 import MORPH_KINDS,prepare_text
from experiments.p546_ortak_baglam.baglam import path
from experiments.p563_uc_sistem_dev_web.tarama import joined
from experiments.p564_kabul_ve_ret.izler import source,closed as previous_closed
from .hazirla import BASE,RUN,SETS,read,save,digest,atomic,pack,stream,require
from .kural import Token,choose

def sentence(text,spans,actions):
    ctx=prepare_text(text)
    by={}
    for s,u in zip(spans,ctx.units,strict=True):
        require((s["kind"],s["start"],s["end"])==(u.kind,u.start,u.end),"P21 birim sınırı")
        if u.group is None:
            continue
        ok=u.kind in MORPH_KINDS and s["complete"]
        by[u.group,u.index]=Token(text[u.start:u.end],path(s["chosen"]) if ok and s["chosen"] else None,
            tuple(path(k) for k in s["keys"]) if ok else ())
    require({str(i) for i,u in enumerate(ctx.units) if u.kind in MORPH_KINDS}==actions.keys(),"Birimler")
    result={}
    for idx,d in actions.items():
        i=int(idx)
        u,s=ctx.units[i],spans[i]
        require((u.start,u.end,s["chosen"],s["route"])==(d["start"],d["end"],d["chosen"],d["base"]),
                "P564 birim hizası")
        g,j=u.group,u.index
        left=tuple(by[g,k] for k in range(j-1,max(-1,j-5),-1))
        right=tuple(by[g,k] for k in range(j+1,min(len(ctx.words(u)),j+8)))
        target,why=choose(d,tuple(s["keys"]),left,right)
        require(target in (d["base"],d["baglam"]),"Arşiv dışı karar")
        result[idx]=dict(route=target,reason=why)
    return result

def paired(data):
    traces=iter(stream(RUN/"izler.jsonl.gz"))
    for label in SETS:
        for item,pred in joined(BASE,label,data[label]):
            trace=next(traces)
            require((trace["panel"],trace["sentence"])==(label,item["sentence"]),"P564 cümle sırası")
            yield label,item,pred,trace["actions"]
    require(next(traces,None) is None,"P564 ek iz")

def closed(out,tag):
    m=read(out/"iz_makbuzu.json")
    require(m["preparation"]==tag and m["hash"]==digest(out/"izler.jsonl.gz")
            and m["source_hash"]==digest(RUN/"izler.jsonl.gz") and m["sentences"]==2497
            and m["slots"]==28065,"P565 iz makbuzu")
    return m

def scan(out,tag,data,tick):
    previous_closed(RUN,read(RUN/"receipt.json")["preparation"])
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("İzler doğrulandı. Ölçümden devam")
        return
    lines=[]
    size=0
    for n,(label,item,pred,actions) in enumerate(paired(data),1):
        trace=sentence(item["text"],pred["P185"]["spans"],actions)
        size+=len(trace)
        lines.append(pack(dict(panel=label,sentence=item["sentence"],trace=trace))+"\n")
        if n%500==0 or n==2497:
            tick(f"{label} · {n}/2497 cümle · {size} sözcük birimi")
    require(len(lines)==2497 and size==28065,"P564 iz kapsamı")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),source_hash=digest(RUN/"izler.jsonl.gz"),
                                  sentences=len(lines),slots=size))
    closed(out,tag)
