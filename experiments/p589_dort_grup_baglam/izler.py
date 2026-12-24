"""P588 özel ad kolunu kapalı izlerinden kur. Ölçüm grupları bu aşamada okunmaz."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p587_dort_grup.izler import context
from experiments.p588_ile_ve_ozel_ad import izler as old
from experiments.p588_ile_ve_ozel_ad.izler import signature, project, closed
from .hazirla import C, RUN, prev, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import Word, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,systems,archive,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P588 iz sırası")
        previous = old.views(systems["ipucu"],line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in previous.items()},
                sid+" P587 ek ipucu ve iki P588 kolu")
        yield panel,doc,previous["ad"],archive,pool,n
    require(next(logs,None) is None,"Fazla P588 kaydı")


def inspect(text,base,archive,pool):
    units = prepare_text(text).units
    require(archive.keys()==pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P588 kabul birimleri")
    words,soft = [],[]
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim sınırı")
        raw = text[u.start:u.end]
        w = Word(raw,s["chosen"]) if s["route"]=="MORPH" else Word(raw)
        hint = w
        if s["route"]=="BPE" and s.get("chosen") and s["chosen"] in (s.get("keys") or ()):
            hint = Word(raw,s["chosen"])
        words.append(w)
        soft.append(hint)
    trace = {}
    for j,d in archive.items():
        i = int(j)
        t,s = words[i],base[i]
        paths = {x["key"]:x["paths"] for x in pool[j]["choices"]}
        require(d["raw"]==t.raw and (d["start"],d["end"])==(s["start"],s["end"])
                and paths=={z["key"]:z["paths"] for z in d["scores"]} and sorted(paths)==s["keys"]
                and s["ids"] in paths[t.key],j+" P578 adayları ve P588 seçimi")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right,sl,sr = ([seq[n] for n in side] for seq in (words,soft) for side in (L,R))
        info = decide(t,d,s.get("reason")=="P574_SHADOW",left,right,sl,sr)
        for arm,v in info["decisions"].items():
            if v["arms"]:
                require(not info["lock"] and v["arms"]==[arm] and v["key"]==t.key and v["alt"]!=t.key
                        and paths[v["alt"]]==[v["ids"]] and v["ids"]!=s["ids"]
                        and all(v["ids"] not in seq for k,seq in paths.items() if k!=v["alt"]),
                        j+" "+arm+" tek ve ayrık fiziksel yol")
        trace[j] = dict(info,raw=t.raw,start=s["start"],end=s["end"],
                        left=[w.raw for w in left],right=[w.raw for w in right],
                        left_keys=[w.key for w in left],right_keys=[w.key for w in right],
                        hints_left=[w.key if not z.key else None for w,z in zip(sl,left)],
                        hints_right=[w.key if not z.key else None for w,z in zip(sr,right)])
    return trace


def views(base,trace):
    result = {"p588":base}
    for arm in ARMS:
        active = {j:v["decisions"][arm] for j,v in trace.items() if v["decisions"][arm]["arms"]}
        result[arm] = project(base,active,arm)
    return result


def seal(out,tag):
    return dict(phase="P589",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
                ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P589 kapalı kararlar")
        tick("Kapalı kararlar doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = accepted = ambiguous = candidates = 0
    for panel,doc,base,archive,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,base,archive,pool)
        hashes = {}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            if arm in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
        slots += n
        accepted += len(trace)
        ambiguous += sum(len(x["scores"])>1 for x in trace.values())
        candidates += sum(len(x["scores"]) for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P589 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
