"""P568 çıkışını değiştirmeden ham öbekleri ve mevcut iki yolu mühürle."""
from collections import defaultdict
import gzip
from context_p21 import prepare_text,MORPH_KINDS
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p567_dort_grup_kabul.izler import Physical
from experiments.p568_ikileme_ve_ozel_ad.izler import (source,output,closed as past_closed,
                                                       batches as prior_batches)
from .hazirla import RUN,read,save,atomic,stream,pack,digest,require
from .kural import Word,find,READINGS

def batches(data):
    past_logs=stream(RUN/"izler.jsonl.gz")
    for panel,item,pred,actions,prior,past,last in prior_batches(data):
        m=next(past_logs)
        require((panel,item["sentence"])==(m["panel"],m["sentence"]) and m["trace"].keys()==last.keys(),
                "P568 iz sırası")
        yield panel,item,pred,actions,prior,past,last,m["trace"]
    require(next(past_logs,None) is None,"Artan P568 izi")

def physical_reading(w,s,key,physical):
    if key not in s["keys"]:
        return dict(key=key,status="aday yok",ids=[])
    if not s["boundary"] or not s["complete"]:
        return dict(key=key,status="sınır veya eksik arama",ids=[])
    ids=(s["chosen_ids"] or []) if s["chosen"]==key else physical.candidate(w.raw,s,key)
    if not ids:
        return dict(key=key,status="kimlik doğrulanamadı",ids=[])
    require(physical.codec.decode(ids)==w.raw and all(0<=x<345127 for x in ids),"P21 aday geri çözümü")
    return dict(key=key,status="doğrulandı",ids=ids)

def sentence(text,pred,past,last,trace,physical):
    groups=defaultdict(list)
    base=pred["P185"]["spans"]
    ids=[]
    replay=[]
    for i,(u,s) in enumerate(zip(prepare_text(text).units,base,strict=True)):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim hizası")
        j=str(i)
        final=output(pred,i,past[j],last[j],trace[j]) if j in trace else s
        ids.extend(final["ids"])
        replay.append((u.start,u.end,final["route"],final["ids"]))
        if u.group is not None:
            valid=u.kind in MORPH_KINDS and s["complete"]
            groups[u.group].append(Word(text[u.start:u.end],u.start,u.end,i,
                                        s["chosen"] if valid else None,tuple(s["keys"]) if valid else ()))
    require(physical.codec.decode(ids)==text,"P568 tam metin geri çözümü")
    probes=[]
    for words in groups.values():
        for w,info in find(text,words):
            s=base[w.index]
            a,b=READINGS[info["phrase"]]
            probes.append(dict(**info,start=w.start,end=w.end,raw=w.raw,
                lexical=physical_reading(w,s,a,physical),contextual=physical_reading(w,s,b,physical)))
    return dict(output_hash=sha(replay),slots=len(trace),probes=probes)

def closed(out,tag):
    m=read(out/"iz_makbuzu.json")
    require(m["preparation"]==tag and m["hash"]==digest(out/"izler.jsonl.gz")
            and m["source_hash"]==digest(RUN/"izler.jsonl.gz") and m["sentences"]==2497 and
            m["slots"]==28065,"P569 iz makbuzu")
    return m

def scan(out,tag,data,tick):
    past_closed(RUN,read(RUN/"receipt.json")["preparation"])
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("İzler doğrulandı. Kaynak karşılaştırmasından devam")
        return
    physical=Physical()
    lines=[]
    slots=0
    for n,(panel,item,pred,_,__,past,last,trace) in enumerate(batches(data),1):
        d=sentence(item["text"],pred,past,last,trace,physical)
        slots+=d["slots"]
        lines.append(pack(dict(panel=panel,sentence=item["sentence"],**d))+"\n")
        if n%500==0 or n==2497:
            tick(f"{panel} · {n}/2497 cümle · {slots} birim")
    require(len(lines)==2497 and slots==28065,"P568 kapsamı")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),source_hash=digest(RUN/"izler.jsonl.gz"),
                                   sentences=len(lines),slots=slots))
    closed(out,tag)
