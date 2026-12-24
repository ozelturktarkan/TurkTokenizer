"""Üç kapalı P563 izinde önce bütün kararları yaz. Kaynak yanıtını sonradan eşle."""
import gzip
from context_p21 import MORPH_KINDS,prepare_text
from experiments.p546_ortak_baglam.baglam import Word,path
from experiments.p563_uc_sistem_dev_web.tarama import joined,manifest
from experiments.p563_uc_sistem_dev_web.veri import raw_inputs
from .hazirla import P,RUN,SETS,MODES,FREQ,read,save,atomic,digest,pack,require
from .kapi import Vote,Context,decide_slot

def source():
    data=raw_inputs()
    m=read(RUN/"tarama_makbuzu.json")
    require(manifest(RUN,m["preparation"],data,read(P/"plan.json"))==m,"Parti sırası")
    return data

def sentence(text,outputs,freq):
    ctx=prepare_text(text)
    spans=outputs["P185"]["spans"]
    units=ctx.units
    neighbors={}
    choices={}
    for i,(s,u) in enumerate(zip(spans,units,strict=True)):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"Ham metin sınırı")
        if u.group is None:
            continue
        raw=text[u.start:u.end]
        morph=u.kind in MORPH_KINDS
        complete=not morph or bool(s["complete"])
        paths=tuple(path(k) for k in s["keys"]) if morph and complete else ()
        neighbors[u.group,u.index]=Word(raw,paths,complete)
        if complete and s["chosen"]:
            choices[u.group,u.index]=path(s["chosen"])
    trace={}
    for i,(s,u) in enumerate(zip(spans,units,strict=True)):
        if u.kind not in MORPH_KINDS:
            continue
        g,j=u.group,u.index
        n=len(ctx.words(u))
        b=Vote.from_span(s)
        pair=tuple(Vote.from_span(outputs[a]["spans"][i]) for a in ("A","B"))
        left=tuple(neighbors[g,k] for k in range(j-1,max(-1,j-11),-1))
        right=tuple(neighbors[g,k] for k in range(j+1,min(n,j+16)))
        item=Context(text[u.start:u.end],tuple(s["keys"]),bool(s["complete"] and s["boundary"]),
            left,right,choices.get((g,j-1)),choices.get((g,j+1)),b,pair)
        result=decide_slot(item,freq)
        trace[str(i)]=dict(start=u.start,end=u.end,base=b.route,chosen=b.key,**result)
    return trace

def closed(out,tag):
    meta=read(out/"iz_makbuzu.json")
    require(meta["preparation"]==tag and meta["hash"]==digest(out/"izler.jsonl.gz")
            and meta["sentences"]==2497,"P564 kapalı iz")
    return meta

def scan(out,tag,data,tick):
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("Kapalı kararlar doğrulandı. Ölçümden devam ediliyor")
        return
    freq=read(FREQ)
    require(freq["scope"]=="P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_FULL" and not freq["authored_counts"],
            "Donmuş doğal sıklıklar")
    lines=[]
    size=0
    for panel in SETS:
        for n,(item,pred) in enumerate(joined(RUN,panel,data[panel]),1):
            actions=sentence(item["text"],pred,freq)
            size+=len(actions)
            lines.append(pack(dict(panel=panel,sentence=item["sentence"],actions=actions))+"\n")
            if n%500==0 or n==len(data[panel]):
                tick(f"{panel} · {n}/{len(data[panel])} cümle · {size} sözcük birimi")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),sentences=len(lines),slots=size))
    closed(out,tag)

def materialize(s,others,target):
    if target==s["route"]:
        return s
    require(target in ("BPE","MORPH") and s["boundary"] and s["complete"] and s["chosen_ids"]
            and s["chosen"] in s["keys"],"Değişen birimin aday yolu")
    if target=="BPE":
        require(all(o["route"]=="BPE" and o["reason"]=="P562_BELOW_THRESHOLD" for o in others)
                and others[0]["ids"]==others[1]["ids"],"Eş BPE kimliği")
        ids=others[0]["ids"]
    else:
        ids=s["chosen_ids"]
        require(s["reason"]=="P180_BPE" and all(o["chosen"]==s["chosen"] and o["chosen_ids"]==ids
                for o in others) and any(o["route"]=="MORPH" and o["ids"]==ids for o in others),
                "P185 dışı fiziksel yol")
    require(ids,"Boş kimlik")
    return dict(s,route=target,ids=ids,reason="P564_"+target)

def restore(pred,actions):
    base=pred["P185"]["spans"]
    require({str(i) for i,s in enumerate(base) if s["kind"] in MORPH_KINDS}==actions.keys(),"İz kapsamı")
    rebuilt={mode:list(base) for mode in MODES}
    for idx,d in actions.items():
        i=int(idx)
        s=base[i]
        require((s["start"],s["end"],s["route"],s["chosen"])==
                (d["start"],d["end"],d["base"],d["chosen"]),"Birim hizası")
        others=[pred[a]["spans"][i] for a in ("A","B")]
        for mode in MODES:
            rebuilt[mode][i]=materialize(s,others,d[mode])
    return rebuilt
