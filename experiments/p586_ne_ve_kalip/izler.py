"""P584 ve P585 kararlarını yeniden eğitim yapmadan kayıtlı izlerinden kur."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p585_esit_liderler import izler as old
from experiments.p585_esit_liderler.izler import closed, signature, project, context
from .hazirla import C, RUN, POOL, prev, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,ties,pool,_,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and
                line["trace"].keys()==ties.keys(),sid+" P585 sırası")
        base = old.views(prior,line["trace"])["genis"]
        require(signature(base)==line["hashes"]["genis"] and signature(prior)==line["hashes"]["p584"],
                sid+" P584 ve P585 geniş kollar")
        yield panel,doc,prior,base,pool,n
    require(next(logs,None) is None,"Fazla P585 kaydı")


def views(base,trace):
    return {"p585":base, **{k:project(base,trace,k) for k in ARMS}}


def seal(out,tag):
    return dict(phase="P586",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,
                focus=82,focus_sentences=74,candidates=507)


def inspect(text,prior,base,pool):
    pending = {str(i) for i,s in enumerate(base) if s["route"]=="MORPH"
               and text[s["start"]:s["end"]].lower()=="ne"}
    if not pending:
        return {}
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    trace = {}
    for j in sorted(pending,key=int):
        i = int(j)
        t,s,p,b = words[i],base[i],pool[j],prior[i]
        choices = p["choices"]
        ranked = {x["key"]:x["paths"] for x in choices}
        require(b["route"]=="MORPH" and sorted(ranked)==s["keys"]==b["keys"] and
                (s["start"],s["end"])==(b["start"],b["end"])==(p["start"],p["end"]) and
                s["ids"] in ranked[t.key] and b["ids"] in ranked[b["chosen"]],j+" eski kararlar ve aday yolları")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right = ([words[n] for n in side] for side in (L,R))
        # BPE komşusunun yalnız kayıtlı adayını kullan. Rotası ve token dizisi sabit kalır.
        neighbor = base[R[0]] if R else {}
        hint = neighbor.get("chosen") if neighbor.get("route")=="BPE" else None
        adj = bool(hint and hint in (neighbor.get("keys") or ()) and Word(right[0].raw,hint).end=="ADJ")
        d = decide(t,Word(t.raw,b["chosen"],t.keys),choices,left,right,adj)
        require(d["arms"] in ([],["baglam"],list(ARMS)),j+" kol kapsamı")
        if d["arms"]:
            require(ranked[d["alt"]]==[d["ids"]] and d["ids"] not in ranked[t.key]
                    and d["alt"]!=t.key,j+" fiziksel seçim")
            if "kalip" in d["arms"]:
                require((d["alt"],d["ids"])==(b["chosen"],b["ids"]),j+" geri alınan P584 yolu")
        trace[j] = dict(d,start=s["start"],end=s["end"],key=t.key,old=b["chosen"],old_ids=b["ids"],
                        left=[x.raw for x in left],right=[x.raw for x in right],
                        left_keys=[x.key for x in left],right_keys=[x.key for x in right],
                        candidates=ranked)
    return trace


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P586 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = focus = sentences = candidates = 0
    for panel,doc,prior,base,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,prior,base,pool)
        hashes = {}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            if arm in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
        slots += n
        focus += len(trace)
        sentences += bool(trace)
        candidates += sum(len(x["candidates"]) for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {focus}/82 ne · {candidates} aday")
    require((len(lines),slots,focus,sentences,candidates)==(2497,28065,82,74,507),"P586 tarama kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
