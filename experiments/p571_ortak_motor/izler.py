"""Canlı motor yalnızca ham metin alır. Parti makbuzları kesintide yeniden kullanılır."""
import gzip
import json
from time import perf_counter
from context_p21 import MORPH_KINDS
from experiments.p563_uc_sistem_dev_web.hazirla import sha
from experiments.p563_uc_sistem_dev_web.tarama import pieces
from experiments.p563_uc_sistem_dev_web.veri import raw_inputs as source
from .hazirla import SETS,read,digest,pack,atomic,save,require
from .motor import ARMS

def marker(tag,panel,name,chunk):
    return dict(phase="P571",preparation=tag,panel=panel,batch=name,n=len(chunk),inputs=sha(chunk))

def paths(out,name):
    folder=out/"partiler"
    return folder/(name+".json.gz"),folder/(name+".sha.json")

def ready(out,meta):
    f,m=paths(out,meta["batch"])
    if not m.is_file():
        return False
    require(f.is_file() and read(m)==dict(meta,sha256=digest(f)),meta["batch"]+" parti makbuzu")
    return True

def manifest(out,tag,data):
    files={}
    count=0
    for panel in SETS:
        for name,chunk in pieces(panel,data[panel]):
            require(ready(out,marker(tag,panel,name,chunk)),name+" eksik parti")
            f,m=paths(out,name)
            files[name]=digest(m)
            count+=len(chunk)
    require(count==2497 and len(files)==51,"P571 bütün partiler")
    return dict(phase="P571",preparation=tag,sentences=count,batches=files)

def closed(out,tag,data):
    m=read(out/"iz_makbuzu.json")
    require(m==manifest(out,tag,data),"P571 iz makbuzu")
    return m

def live(engine,item,cfg):
    start=perf_counter()
    raw=item["text"]
    result,proof=engine.inspect_sentence(raw)
    elapsed=perf_counter()-start
    require(result["raw"]==raw==engine.decode(result["input_ids"]) and result["components"]==cfg["models"]
            and result["layers"]==cfg["engine"] and not result["production_selected"],"P571 canlı sonuç")
    spans=proof["spans"]
    require(set(proof["arms"])==set(ARMS) and set(proof["stages"])==
        {str(i) for i,v in enumerate(spans) if v["kind"] in MORPH_KINDS},"P571 canlı kapsam")
    require(result["input_ids"]==[i for v in spans for i in v["ids"]],"P571 çıkış dizisi")
    return dict(sentence=item["sentence"],text_sha=sha(raw),seconds=elapsed,
                tokens=len(result["input_ids"]),**proof)

def scan(out,tag,data,tick,cfg,engine):
    receipt=out/"iz_makbuzu.json"
    if receipt.exists():
        closed(out,tag,data)
        tick("51 kayıtlı parti doğrulandı. Ölçümden devam")
        return
    (out/"partiler").mkdir(exist_ok=True)
    n=reused=0
    for panel in SETS:
        for name,chunk in pieces(panel,data[panel]):
            meta=marker(tag,panel,name,chunk)
            if ready(out,meta):
                reused+=len(chunk)
            else:
                rows=[live(engine,item,cfg) for item in chunk]
                f,m=paths(out,name)
                atomic(f,gzip.compress(pack(rows).encode("utf8"),compresslevel=3,mtime=0))
                save(m,dict(meta,sha256=digest(f)))
            n+=len(chunk)
            tick(f"{panel} · {name} · {n}/2497 cümle · {reused} kayıtlı")
    save(receipt,manifest(out,tag,data))

def predictions(out,panel,items):
    for name,chunk in pieces(panel,items):
        f,_=paths(out,name)
        rows=json.loads(gzip.decompress(f.read_bytes()))
        for v,item in zip(rows,chunk,strict=True):
            require((v["sentence"],v["text_sha"])==(item["sentence"],sha(item["text"])),name+" sıra")
            yield v
