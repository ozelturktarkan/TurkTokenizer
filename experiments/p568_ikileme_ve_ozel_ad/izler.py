"""Önce etiketsiz karar izlerini kapat. Yalnız P566 veya P567 çıktısı kullanılabilir."""
import gzip
from context_p21 import MORPH_KINDS,prepare_text
from experiments.p567_dort_grup_kabul.izler import (source,batches as previous_batches,previous,
    neighborhood,closed as past_closed)
from .hazirla import RUN,read,save,atomic,digest,pack,stream,require
from .kural import Word,decision,PAIR

def batches(data):
    logs=stream(RUN/"izler.jsonl.gz")
    for label,item,pred,actions,prior,past in previous_batches(data):
        m=next(logs)
        require((m["panel"],m["sentence"])==(label,item["sentence"]) and
                m["trace"].keys()==past.keys(),"P567 iz hizası")
        yield label,item,pred,actions,prior,past,m["trace"]
    require(next(logs,None) is None,"Fazla P567 izi")

def output(pred,i,past,prior,d):
    s=previous(pred,i,past)
    require((s["start"],s["end"],s["chosen"],s["route"])==
        (d["start"],d["end"],prior["chosen"],prior["before"]) and
        d["before"]==prior["route"] and d["route"] in (prior["route"],s["route"]),"P566 ve P567 yolu")
    if d["route"]!=d["before"]:
        require(prior["veto"] and prior["route"]=="BPE" and d["route"]==s["route"]=="MORPH"
            and s["complete"] and s["boundary"] and s["ids"]==s["chosen_ids"] and s["chosen"] in s["keys"],
            "Arşiv dışı kabul")
    if prior["veto"] and d["route"]=="BPE":
        require(prior["fallback"],"Eksik BPE kimliği")
        return dict(s,route="BPE",ids=prior["fallback"],reason="P567_BPE")
    return s

def sentence(text,pred,past,prior,codec):
    units=prepare_text(text).units
    base=pred["P185"]["spans"]
    idx={}
    for i,(u,s) in enumerate(zip(units,base,strict=True)):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 sınırı")
        if u.kind not in MORPH_KINDS:
            continue
        t=prior[str(i)]
        require((t["start"],t["end"],t["chosen"],t["before"])==
                (u.start,u.end,s["chosen"],past[str(i)]["route"]) and
                t["veto"]==(t["before"]!=t["route"]),"P567 birimi")
        w=Word(text[u.start:u.end],s["chosen"],tuple(s["keys"]),
               bool(s["boundary"] and s["complete"] and s["chosen_ids"]),t["before"],t["route"],t["reason"])
        idx[u.group,u.index]=u,w
    trace={}
    ids=[]
    for i,(u,s) in enumerate(zip(units,base,strict=True)):
        if u.kind not in MORPH_KINDS:
            ids.extend(s["ids"])
            continue
        pos=u.group,u.index
        j=str(i)
        w=idx[pos][1]
        left=neighborhood(pos,-1,idx,text)
        right=neighborhood(pos,1,idx,text)
        d=decision(w,left,right)
        current=dict(start=u.start,end=u.end,before=w.route,prior_reason=w.reason,**d)
        unit=output(pred,i,past[j],prior[j],current)
        ids.extend(unit["ids"])
        trace[j]=current
    pair=[d for d in trace.values() if d["prior_reason"]==PAIR and d["route"]!=d["before"]]
    require(len(pair)%2==0 and trace.keys()==prior.keys() and codec.decode(ids)==text,"İkileme ve geri çözüm")
    return trace

def closed(out,tag):
    m=read(out/"iz_makbuzu.json")
    require(m["preparation"]==tag and m["hash"]==digest(out/"izler.jsonl.gz") and
            m["source_hash"]==digest(RUN/"izler.jsonl.gz") and m["sentences"]==2497 and
            m["slots"]==28065,"P568 iz makbuzu")
    return m

def scan(out,tag,data,tick):
    past_closed(RUN,read(RUN/"receipt.json")["preparation"])
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("Kapalı kararlar doğrulandı. Ölçümden devam")
        return
    from codec_p21 import Tokenizer
    codec=Tokenizer()
    require(len(codec.entries)==345127,"P21 kimlikleri")
    lines=[]
    size=0
    for n,(panel,item,pred,actions,prior,past,last) in enumerate(batches(data),1):
        trace=sentence(item["text"],pred,past,last,codec)
        size+=len(trace)
        lines.append(pack(dict(panel=panel,sentence=item["sentence"],trace=trace))+"\n")
        if n%500==0 or n==2497:
            tick(f"{panel} · {n}/2497 cümle · {size} birim")
    require(len(lines)==2497 and size==28065,"P567 kapsamı")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),source_hash=digest(RUN/"izler.jsonl.gz"),
                                   sentences=len(lines),slots=size))
    closed(out,tag)
