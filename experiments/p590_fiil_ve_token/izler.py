"""P589 geniş seçimleri üzerinde iki kolu etiketlere erişmeden kaydet."""
import gzip
from codec_p21 import Tokenizer
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p589_dort_grup_baglam import izler as old
from experiments.p589_dort_grup_baglam.izler import signature, project, closed
from .hazirla import C, RUN, prev, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,_,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P589 iz sırası ve aday birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},sid+" P589 kimlikleri")
        yield panel,doc,systems["genis"],line["trace"],pool,n
    require(next(logs,None) is None,"Fazla P589 kaydı")


def inspect(text,base,archive,pool):
    require(archive.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P589 kabul birimleri")
    trace = {}
    for j,d in archive.items():
        s = base[int(j)]
        key,ids = s["chosen"],s["ids"]
        paths = {x["key"]:x["paths"] for x in pool[j]["choices"]}
        require(paths=={x["key"]:x["paths"] for x in d["scores"]} and len(paths)==len(d["scores"])
                and sorted(paths)==s["keys"] and ids in paths[key] and d["raw"]==text[s["start"]:s["end"]]
                and (d["start"],d["end"])==(s["start"],s["end"]),j+" adaylar ve taban yolu")
        votes = decide(key,ids,d)
        for arm,v in votes.items():
            if v["arms"]:
                require(v["arms"]==[arm] and v["key"]==key and paths[v["alt"]]==[v["ids"]]
                        and v["ids"]!=ids and len(v["siblings"])==1 and not d["lock"]
                        and paths[v["siblings"][0]]==[v["ids"]],j+" adlaşma çifti")
        trace[j] = dict(key=key,ids=ids,raw=d["raw"],start=d["start"],end=d["end"],
                        candidates=len(paths),decisions=votes)
    return trace


def views(base,trace):
    result = {"p589":base}
    for arm in ARMS:
        active = {j:v["decisions"][arm] for j,v in trace.items() if v["decisions"][arm]["arms"]}
        result[arm] = project(base,active,arm)
    return result


def seal(out,tag):
    return dict(phase="P590",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
                ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P590 kapalı kararlar")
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
        ambiguous += sum(x["candidates"]>1 for x in trace.values())
        candidates += sum(x["candidates"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P590 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
