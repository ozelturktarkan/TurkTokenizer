"""P583 bağlam kararlarını kur ve iki lideri aynı sabit bağlamla karşılaştır."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p583_yer_zamiri_ve_koruma import izler as old
from experiments.p583_yer_zamiri_ve_koruma.izler import closed, signature, project, context
from .hazirla import C, RUN, TIES, POOL, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decide, P2, DAT


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    candidates = stream(POOL/"izler.jsonl.gz")
    for panel,doc,prior,ties,n in old.batches(data):
        line,pool = next(logs),next(candidates)
        sid = doc["sentence"]
        require(all((x["panel"],x["sentence"])==(panel,sid) for x in (line,pool)),sid+" kayıt sırası")
        base = old.views(prior,line["trace"])["baglam"]
        require(signature(base)==line["hashes"]["baglam"],sid+" P583 bağlam kimlikleri")
        yield panel,doc,base,ties,pool["trace"],n
    require(next(logs,None) is None and next(candidates,None) is None,"Fazla P583 veya P578 kaydı")


def views(base,trace):
    return {"baglam":base, **{k:project(base,trace,k) for k in ARMS}}


def seal(out,tag):
    return dict(phase="P584",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                ties=digest(TIES/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,all_ties=13374,pairs=6299)


def inspect(text,base,ties,pool):
    pending = {j:x for j,x in ties.items() if x["tied"]==2}
    if not pending:
        return {}
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    trace = {}
    for j,x in pending.items():
        i = int(j)
        t,s,p = words[i],base[i],pool[j]
        choices = p["choices"]
        ranked = {z["key"]:z for z in choices}
        top = {z["key"]:z["paths"] for z in x["scores"]}
        require(s["route"]=="MORPH" and sorted(ranked)==s["keys"] and s["ids"] in ranked[t.key]["paths"]
                and (s["start"],s["end"])==(x["start"],x["end"])==(p["start"],p["end"])
                and x["level"]==p["grade"] and len(top)==len(x["scores"])==p["tied"]==2
                and top=={z["key"]:z["paths"] for z in choices if z["grade"]==p["grade"]},
                j+" P578 yolları ve P582 liderleri")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right = ([words[n] for n in side] for side in (L,R))
        require([v.raw for v in left]==x["left"] and [v.raw for v in right]==x["right"],j+" P582 bağlamı")
        beyond = context(units,words,L[1],-1) if len(L)>=2 and left[1].raw=="," else []
        parallel = bool(beyond and words[beyond[0]].has(P2) and words[beyond[0]].has(DAT))
        d = decide(t,x,choices,left,right,text[:s["start"]],parallel)
        require(d["arms"] in ([],["genis"],list(ARMS)),j+" kol kapsamı")
        if d["arms"]:
            require(not d["hold"] and x["stable"] and x["mode"]=="erteleme" and not x["lock"]
                    and top[d["alt"]]==[d["ids"]] and d["ids"] not in ranked[t.key]["paths"]
                    and d["alt"]!=t.key,j+" fiziksel seçim sınırı")
        trace[j] = dict(d,start=s["start"],end=s["end"],key=t.key,left=x["left"],right=x["right"],
                        parallel=parallel,left_keys=[v.key for v in left],right_keys=[v.key for v in right])
    return trace


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P584 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = ties = pairs = 0
    for panel,doc,base,saved,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,base,saved,pool)
        hashes = {}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            if arm in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
        slots += n
        ties += len(saved)
        pairs += len(trace)
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {pairs}/6299 eşit çift")
    require((len(lines),slots,ties,pairs)==(2497,28065,13374,6299),"P584 tarama kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
