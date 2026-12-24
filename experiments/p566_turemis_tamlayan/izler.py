"""Kuralı etiket, panel veya hedef adresi vermeden tüm kayıtlı birimlere uygula."""
import gzip
from context_p21 import prepare_text,MORPH_KINDS
from experiments.p565_baglam_kaniti.izler import source,paired,closed as previous_closed
from .hazirla import RUN,FREQ,read,save,atomic,digest,pack,stream,require
from .kural import Unit,inspect_unit

def archived(data):
    priors=stream(RUN/"izler.jsonl.gz")
    for panel,item,pred,actions in paired(data):
        row=next(priors)
        require((panel,item["sentence"])==(row["panel"],row["sentence"]) and
                row["trace"].keys()==actions.keys(),"P565 iz hizası")
        yield panel,item,pred,actions,row["trace"]
    require(next(priors,None) is None,"Artan P565 izi")

def adjacent(text,before,after):
    if not before or before.group is None or before.group!=after.group or before.index+1!=after.index:
        return False
    gap=text[before.end:after.start]
    return bool(gap) and all(c in " \t\u00a0" for c in gap)

def sentence(text,spans,prior,words):
    units=prepare_text(text).units
    index={}
    for i,(u,s) in enumerate(zip(units,spans,strict=True)):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim hizası")
        if u.kind not in MORPH_KINDS:
            continue
        route=prior[str(i)]["route"]
        require(route in ("BPE","MORPH"),"P565 rotası")
        ready=bool(s["complete"] and s["boundary"] and s["chosen_ids"])
        word=Unit(text[u.start:u.end],s["chosen"],tuple(s["keys"]),ready,s["route"],route)
        index[u.group,u.index]=(i,u,word)
    require(len(index)==len(prior),"Birim kapsamı")
    result={}
    for (g,j),(i,u,word) in index.items():
        prev=index.get((g,j-1))
        left=outer=None
        if prev and adjacent(text,prev[1],u):
            left=prev[2]
            earlier=index.get((g,j-2))
            if earlier and adjacent(text,earlier[1],prev[1]):
                outer=earlier[2]
        d=inspect_unit(word,left,outer,words)
        require(d["route"]==word.current or (word.current=="MORPH" and d["route"]==word.original=="BPE"),
                "P565 dışı açma")
        result[str(i)]=dict(start=u.start,end=u.end,before=word.current,**d)
    require(result.keys()==prior.keys(),"Karar kapsamı")
    return result

def closed(out,tag):
    m=read(out/"iz_makbuzu.json")
    require(m["preparation"]==tag and m["hash"]==digest(out/"izler.jsonl.gz")
            and m["source_hash"]==digest(RUN/"izler.jsonl.gz") and m["sentences"]==2497
            and m["slots"]==28065,"P566 iz makbuzu")
    return m

def scan(out,tag,data,tick):
    previous_closed(RUN,read(RUN/"receipt.json")["preparation"])
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("P566 izleri doğrulandı. Ölçümden devam")
        return
    freq=read(FREQ)
    require(freq["scope"]=="P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_FULL" and not freq["authored_counts"],
            "Donmuş P21 doğal sıklıkları")
    lines=[]
    size=0
    for n,(panel,item,pred,actions,prior) in enumerate(archived(data),1):
        trace=sentence(item["text"],pred["P185"]["spans"],prior,freq["words"])
        size+=len(trace)
        lines.append(pack(dict(panel=panel,sentence=item["sentence"],trace=trace))+"\n")
        if n%500==0 or n==2497:
            tick(f"{panel} · {n}/2497 cümle · {size} sözcük birimi")
    require(len(lines)==2497 and size==28065,"P565 iz kapsamı")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),source_hash=digest(RUN/"izler.jsonl.gz"),
                                  sentences=len(lines),slots=size))
    closed(out,tag)
