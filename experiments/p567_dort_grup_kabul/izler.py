"""P566 izleriyle bütün ham birimleri denetle. Hedef tablosu burada okunmaz."""
import gzip
from context_p21 import MORPH_KINDS,prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p564_kabul_ve_ret.izler import materialize
from experiments.p566_turemis_tamlayan.izler import archived,closed as old_closed,source,adjacent
from .hazirla import RUN,FREQ,read,save,atomic,digest,pack,stream,require
from .kural import Token,decision

def batches(data):
    past=stream(RUN/"izler.jsonl.gz")
    for label,item,pred,actions,prior in archived(data):
        m=next(past)
        require((m["panel"],m["sentence"])==(label,item["sentence"]) and
                m["trace"].keys()==prior.keys(),"P566 iz hizası")
        yield label,item,pred,actions,prior,m["trace"]
    require(next(past,None) is None,"Fazla P566 izi")

def previous(pred,i,t):
    s=pred["P185"]["spans"][i]
    return materialize(s,[pred[k]["spans"][i] for k in ("A","B")],t["route"])

class Physical:
    def __init__(self):
        from codec_p21 import Tokenizer
        from typed_candidates_p21 import Analyzer
        from stable_p21 import verify_lock
        self.codec=Tokenizer()
        self.engine=Analyzer()
        self.cache={}
        lock=verify_lock()
        require(self.engine.manifest()==lock["native_manifest"] and len(self.codec.entries)==345127,
                "P21 aday motoru ve kimlikler")

    def candidate(self,raw,s,key):
        from candidates_p21 import encodable,encode_path
        require(s["complete"] and s["boundary"] and key in s["keys"] and key!=s["chosen"],"Alternatif sınırı")
        code=(raw,s["physical_order"],key)
        if code not in self.cache:
            native=self.engine.candidates(raw)
            paths=native["paths"]
            require(native["search_complete"] and sorted({p["key"] for p in paths})==s["keys"]
                and sha([(p["key"],p["parts"]) for p in paths])==s["physical_order"],"P563 aday sırası")
            values={tuple(map(int,encode_path(p,self.codec,raw))) for p in paths
                    if p["key"]==key and encodable(p,self.codec)}
            ids=list(next(iter(values))) if len(values)==1 else []
            if ids:
                require(self.codec.decode(ids)==raw and all(0<=x<345127 for x in ids),"Alternatif kimlikleri")
            self.cache[code]=ids
        return self.cache[code]

    def fallback(self,raw):
        ids=list(map(int,self.codec.encode_bytes(raw.encode("utf8"))))
        lo,hi=self.codec.ranges["bpe"]
        require(ids and all(lo<=x<hi for x in ids) and self.codec.decode(ids)==raw,"BPE geri çözüm")
        return ids

def neighborhood(pos,step,index,text):
    out=[]
    g,j=pos
    u=index[pos][0]
    for _ in range(6):
        j+=step
        pair=index.get((g,j))
        if pair is None:
            break
        v,t=pair
        a,b=(v,u) if step<0 else (u,v)
        if not adjacent(text,a,b):
            break
        out.append(t)
        u=v
    return tuple(out)

def sentence(text,pred,past,words,physical):
    units=prepare_text(text).units
    base=pred["P185"]["spans"]
    index={}
    for i,(u,s) in enumerate(zip(units,base,strict=True)):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birimi")
        if u.kind not in MORPH_KINDS:
            continue
        t=past[str(i)]
        require((t["start"],t["end"])==(u.start,u.end) and t["route"] in ("BPE","MORPH"),"P566 yolu")
        ready=bool(s["boundary"] and s["complete"] and s["chosen_ids"])
        index[u.group,u.index]=u,Token(text[u.start:u.end],s["chosen"],tuple(s["keys"]),ready,t["route"]=="MORPH")
    trace={}
    ids=[]
    for i,(u,s) in enumerate(zip(units,base,strict=True)):
        if u.kind not in MORPH_KINDS:
            ids.extend(s["ids"])
            continue
        j=str(i)
        pos=u.group,u.index
        t=index[pos][1]
        left=neighborhood(pos,-1,index,text)
        right=neighborhood(pos,1,index,text)
        other=tuple(pred[k]["spans"][i]["chosen"] for k in ("A","B"))
        d=decision(t,left,right,text[:u.start],text[u.end:],other,words)
        alt_ids=physical.candidate(t.raw,s,d["alt"]) if d["alt"] else []
        if d["alt"] and not alt_ids:
            d["veto"]=False
        b=previous(pred,i,past[j])
        veto=d["veto"]
        require(not veto or (t.accept and t.p and b["route"]=="MORPH"),"Önceki ret açılamaz")
        fallback=physical.fallback(t.raw) if veto else []
        ids.extend(fallback or b["ids"])
        trace[j]=dict(start=u.start,end=u.end,before=b["route"],route="BPE" if veto else b["route"],
            alt_ids=alt_ids,fallback=fallback,chosen=s["chosen"],candidates=len(t.keys),**d)
    require(trace.keys()==past.keys() and physical.codec.decode(ids)==text,"P567 tam metin geri çözümü")
    return trace

def closed(out,tag):
    m=read(out/"iz_makbuzu.json")
    require(m["preparation"]==tag and m["hash"]==digest(out/"izler.jsonl.gz")
        and m["source_hash"]==digest(RUN/"izler.jsonl.gz") and m["sentences"]==2497
        and m["slots"]==28065,"P567 iz makbuzu")
    return m

def scan(out,tag,data,tick):
    old_closed(RUN,read(RUN/"receipt.json")["preparation"])
    if (out/"iz_makbuzu.json").exists():
        closed(out,tag)
        tick("Kapalı izler doğrulandı. Ölçümden devam")
        return
    freq=read(FREQ)
    require(freq["scope"]=="P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_FULL" and not freq["authored_counts"],
            "P21 doğal sıklıkları")
    physical=Physical()
    lines=[]
    size=0
    for n,(panel,item,pred,actions,prior,past) in enumerate(batches(data),1):
        trace=sentence(item["text"],pred,past,freq["words"],physical)
        size+=len(trace)
        lines.append(pack(dict(panel=panel,sentence=item["sentence"],trace=trace))+"\n")
        if n%250==0 or n==2497:
            tick(f"{panel} · {n}/2497 cümle · {size} birim · {len(physical.cache)} ayrı rakip")
    require(len(lines)==2497 and size==28065,"P566 kapsamı")
    f=out/"izler.jsonl.gz"
    atomic(f,gzip.compress("".join(lines).encode(),compresslevel=3,mtime=0))
    save(out/"iz_makbuzu.json",dict(preparation=tag,hash=digest(f),source_hash=digest(RUN/"izler.jsonl.gz"),
                                   sentences=len(lines),slots=size,alternatives=len(physical.cache)))
    closed(out,tag)
