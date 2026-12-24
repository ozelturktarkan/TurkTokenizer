"""Önce bütün metinleri ve öneri yollarını kaynak tablolarından ayrı kaydet."""
import gzip
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p567_dort_grup_kabul.izler import Physical
from experiments.p569_kaynak_ve_gorev.izler import source,batches as previous_batches,output,closed as prior_closed
from .hazirla import RUN,ARMS,read,save,atomic,stream,pack,digest,require
from .kural import Cue,pair,decide

def batches(data):
    logs=stream(RUN/"izler.jsonl.gz")
    for args in previous_batches(data):
        panel,item=args[:2]
        prev=next(logs)
        require((panel,item["sentence"],len(args[-1]))==(prev["panel"],prev["sentence"],prev["slots"]),
                "P569 cümle sırası")
        yield (*args,prev["output_hash"])
    require(next(logs,None) is None,"Artan P569 kaydı")

def baseline(pred,past,last,trace,stamp):
    spans=list(pred["P185"]["spans"])
    for j,d in trace.items():
        i=int(j)
        spans[i]=output(pred,i,past[j],last[j],d)
    require(signature(spans)==stamp,"P569 sabit çıkışı")
    return spans

def signature(spans):
    return sha([(v["start"],v["end"],v["route"],v["ids"]) for v in spans])

def neighbors(text,units,spans,i,step):
    cues=[]
    g=units[i].group
    for j in range(i+step,len(units) if step>0 else -1,step):
        u=units[j]
        raw=text[u.start:u.end]
        if u.kind=="LAYOUT":
            if not all(c in " \t\u00a0" for c in raw):
                break
            continue
        if g is None or u.group!=g:
            break
        s=spans[j]
        k=s["chosen"] if (s["boundary"] and s["complete"] and s["chosen_ids"] and s["chosen"] in s["keys"]) else None
        cues.append(Cue(raw,k))
        if len(cues)>=5 or raw in {".",",","?","!",";",":","…","(",")","—"}:
            break
    return cues

def project(base,trace,arm):
    # Bir karşılaştırma kopyası. Kabul olasılığı veya kalibrasyon taşınmaz.
    spans=list(base)
    for j,d in trace.items():
        i=int(j)
        b=base[i]
        require((b["start"],b["end"],b["chosen"],b["ids"],b["route"])==
                (d["start"],d["end"],d["key"],d["ids"],"MORPH") and
                pair(d["key"],d["alt"]) and d["alt"] in b["keys"] and d["alt_ids"],"Öneri kapsamı")
        if d[arm]:
            spans[i]=dict(b,chosen=d["alt"],chosen_ids=d["alt_ids"],ids=d["alt_ids"],
                          prob=None,risk=None,reason="P570_SHADOW")
    return spans

def sentence(text,pred,past,last,trace,stamp,physical):
    base=baseline(pred,past,last,trace,stamp)
    units=prepare_text(text).units
    found={}
    for i,(u,s) in enumerate(zip(units,base,strict=True)):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 sınırı")
        j=str(i)
        if j not in last or not pair(s["chosen"],last[j]["alt"]):
            continue
        v=last[j]
        raw=text[u.start:u.end]
        k=v["alt"]
        require(s["boundary"] and s["complete"] and s["chosen"]==v["chosen"] and
                s["chosen"] in s["keys"] and k in s["keys"] and s["route"]=="MORPH"
                and s["ids"]==s["chosen_ids"] and physical.codec.decode(s["ids"])==raw,
                "P569 özgün fiziksel yol")
        ids=physical.candidate(raw,s,k)
        require(ids and ids==v["alt_ids"] and ids!=s["ids"] and physical.codec.decode(ids)==raw
                and all(0<=x<345127 for x in ids),"P567 ve P21 alternatif kimliği")
        left,right=(neighbors(text,units,base,i,step) for step in (-1,1))
        d=decide(s["chosen"],k,s["keys"],left,right)
        extra=[dict(key=x,ids=physical.candidate(raw,s,x)) for x in d["plural"]]
        found[j]=dict(start=u.start,end=u.end,raw=raw,key=s["chosen"],ids=s["ids"],alt=k,alt_ids=ids,
                      left=[vars(w) for w in left],right=[vars(w) for w in right],third=extra,**d)
    hashes={}
    for arm in ARMS:
        spans=project(base,found,arm)
        require(physical.codec.decode([x for s in spans for x in s["ids"]])==text,"Tam metin geri çözümü")
        hashes[arm]=signature(spans)
    return dict(slots=len(trace),base=stamp,hashes=hashes,trace=found)

def closed(out,tag):
    m=read(out/"iz_makbuzu.json")
    require(m["preparation"]==tag and m["hash"]==digest(out/"izler.jsonl.gz") and
            m["source_hash"]==digest(RUN/"izler.jsonl.gz") and
            (m["sentences"],m["slots"],m["pairs"])==(2497,28065,165),"P570 iz makbuzu")
    return m

def scan(out,tag,data,tick):
    prior_closed(RUN,read(RUN/"receipt.json")["preparation"])
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("Kapalı izler doğrulandı. Karşılaştırmadan devam")
        return
    physical=Physical()
    lines=[]
    slots=pairs=0
    for n,(panel,item,pred,_,__,past,last,trace,stamp) in enumerate(batches(data),1):
        d=sentence(item["text"],pred,past,last,trace,stamp,physical)
        slots+=d["slots"]
        pairs+=len(d["trace"])
        lines.append(pack(dict(panel=panel,sentence=item["sentence"],**d))+"\n")
        if n%500==0 or n==2497:
            tick(f"{panel} · {n}/2497 cümle · {slots} birim · {pairs} çift")
    require((len(lines),slots,pairs)==(2497,28065,165),"P569 ve P570 kapsamı")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),source_hash=digest(RUN/"izler.jsonl.gz"),
                                   sentences=len(lines),slots=slots,pairs=pairs))
    closed(out,tag)
