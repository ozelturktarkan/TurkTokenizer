"""P580'in kapalı izlerini oku. Kararları kaynak puanlamasından önce kaydet."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p580_zayif_kanit import izler as old
from experiments.p580_zayif_kanit.izler import closed, signature, project, context
from .hazirla import C, BASE, RUN, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, END, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel, doc, base, n in old.batches(data):
        saved = next(logs)
        sid = doc["sentence"]
        require((saved["panel"],saved["sentence"])==(panel,sid),sid+" P580 sırası")
        prior = old.views(base,saved["trace"])
        require({k:signature(v) for k,v in prior.items()}==saved["hashes"],sid+" P580 fiziksel yolları")
        yield panel, doc, prior, saved["trace"], n
    require(next(logs,None) is None,"Fazla P580 cümlesi")


def views(prior,trace):
    return {**prior, **{k:project(prior["baglam"],trace,k) for k in ARMS}}


def seal(out,tag):
    return dict(phase="P581", preparation=tag, source=digest(RUN/"izler.jsonl.gz"),
                base=digest(BASE/"izler.jsonl.gz"), hash=digest(out/"izler.jsonl.gz"),
                sentences=2497, slots=28065, leaders=1051, narrow=10, wide_only=1)


def inspect(text,base,trace):
    proposals = {j:x for j,x in trace.items() if x["arms"]}
    if not proposals:
        return {}
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]), "P21 birim sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    out = {}
    for j,x in proposals.items():
        i = int(j)
        t,s = words[i],base[i]
        require(x["mode"]=="öneri" and x["stable"] and not x["same_ids"] and x["ids"]
                and x["arms"] in (["dar","genis"],["genis"]) and x["ids"]!=s["ids"]
                and (s["start"],s["end"],t.key)==(x["start"],x["end"],x["key"])
                and x["alt"] in t.keys and x["alt"]!=t.key, j+" P580 aday kimliği")
        alt = Word(t.raw,x["alt"],t.keys)
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        require([w.raw for w in left]==x["left"] and [w.raw for w in right]==x["right"],
                j+" P580 bağlamı")
        complete = len(right)<7 or right[-1].raw in END
        narrow = "dar" in x["arms"]
        d = decide(t,alt,left,right,narrow,complete)
        require((not d["arms"] or narrow) and set(d["arms"])<=set(ARMS), j+" dar kol sınırı")
        out[j] = dict(d,start=s["start"],end=s["end"],key=t.key,alt=alt.key,ids=x["ids"],
                      narrow=narrow,right_keys=[w.key for w in right])
    return out


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P581 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = leaders = narrow = wide_only = 0
    for panel,doc,prior,saved,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,prior["baglam"],saved)
        hashes = {}
        for arm,spans in views(prior,trace).items():
            hashes[arm] = signature(spans)
            if arm in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,
                        sid+" "+arm+" geri çözüm")
        slots += n
        leaders += len(saved)
        narrow += sum(x["narrow"] for x in trace.values())
        wide_only += sum(not x["narrow"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {narrow} dar öneri · {wide_only} ayrı kontrol")
    require((len(lines),slots,leaders,narrow,wide_only)==(2497,28065,1051,10,1),"P581 tarama kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
