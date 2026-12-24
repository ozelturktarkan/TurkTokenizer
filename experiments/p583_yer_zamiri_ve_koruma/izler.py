"""Karar aşamasında yalnız P582 izleri, fiziksel adaylar ve ham bağlam okunur."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p582_esit_adaylar import izler as old
from experiments.p582_esit_adaylar.izler import closed, signature, project, context
from .hazirla import C, BASE, RUN, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,base,_,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P582 sırası")
        prior = old.views(base,line["trace"])
        require({k:signature(v) for k,v in prior.items()}==line["hashes"],sid+" P582 kimlikleri")
        yield panel,doc,prior,line["trace"],n
    require(next(logs,None) is None,"Fazla P582 cümlesi")


def views(prior,trace):
    return {**prior, **{k:project(prior["dar"],trace,k) for k in ARMS}}


def seal(out,tag):
    return dict(phase="P583",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                base=digest(BASE/"izler.jsonl.gz"),hash=digest(out/"izler.jsonl.gz"),
                sentences=2497,slots=28065,ties=13374,shared=22,proposals=27,proposal_sentences=21)


def inspect(text,prior,saved):
    pending = {j:d for j,d in saved.items() if d["arms"]==["genis"]}
    if not pending:
        return {}
    base = prior["dar"]
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    out = {}
    for j,x in pending.items():
        i = int(j)
        t,s,w = words[i],base[i],prior["genis"][i]
        scores = {z["key"]:z for z in x["scores"]}
        require(x["mode"]=="öneri" and x["stable"] and not x["lock"] and x["ids"]
                and (s["start"],s["end"],t.key)==(x["start"],x["end"],x["key"])
                and (w["chosen"],w["ids"])==(x["alt"],x["ids"]) and s["ids"]!=w["ids"]
                and x["alt"] in t.keys and x["alt"]!=t.key and scores[x["alt"]]["paths"]==[w["ids"]],
                j+" P582 fiziksel alternatif")
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        require([v.raw for v in left]==x["left"] and [v.raw for v in right]==x["right"],j+" P582 bağlamı")
        q = Word(t.raw,x["alt"],t.keys)
        d = decide(t,q,left,right)
        require(set(d["arms"])<=set(ARMS),j+" kol")
        out[j] = dict(d,start=s["start"],end=s["end"],key=t.key,alt=q.key,ids=w["ids"],
                      left_keys=[v.key for v in left],right_keys=[v.key for v in right])
    return out


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P583 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = ties = shared = proposals = sentences = 0
    for panel,doc,prior,saved,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,prior,saved)
        hashes = {}
        for arm,spans in views(prior,trace).items():
            hashes[arm] = signature(spans)
            if arm in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,
                        sid+" "+arm+" geri çözüm")
        slots += n
        ties += len(saved)
        shared += sum(d["arms"]==["dar","genis"] for d in saved.values())
        proposals += len(trace)
        sentences += bool(trace)
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {proposals} öneri · {sentences} farklı cümle")
    require((len(lines),slots,ties,shared,proposals,sentences)==(2497,28065,13374,22,27,21),
            "P583 tarama kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
