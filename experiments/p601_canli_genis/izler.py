"""Yerel CPU ile ham metin çözümleme. P600 ve kaynak puanları bu aşamaya girmez."""
import gzip
import json
from time import perf_counter
from experiments.p563_uc_sistem_dev_web.hazirla import SETS,pack,sha
from experiments.p563_uc_sistem_dev_web.tarama import pieces
from experiments.p563_uc_sistem_dev_web.veri import raw_inputs
from .hazirla import atomic, save, require, read, digest


def source():
    data = raw_inputs()
    for group in data.values():
        require(all(set(x)=={"text","sentence","document"} for x in group),"Yalnız ham metin ve sıra")
    return data


def batches(data):
    for panel in SETS:
        for name,items in pieces(panel,data[panel]):
            yield panel,name,items


def paths(out,name):
    return out/"partiler"/(name+".json.gz"),out/"partiler"/(name+".sha.json")


def marker(tag,panel,name,items):
    return dict(phase="P601",preparation=tag,panel=panel,batch=name,n=len(items),inputs=sha(items))


def ready(out,meta):
    data,info = paths(out,meta["batch"])
    if not info.is_file():
        return False
    require(data.is_file() and read(info)==dict(meta,sha256=digest(data)),meta["batch"]+" · parti kimliği")
    return True


def manifest(out,tag,data):
    proofs = {}
    count = 0
    for panel,name,items in batches(data):
        require(ready(out,marker(tag,panel,name,items)),name+" · eksik parti")
        proofs[name] = digest(paths(out,name)[1])
        count += len(items)
    require(len(proofs)==51 and count==2497,"P601 · 51 parti ve 2.497 cümle")
    return dict(phase="P601",preparation=tag,sentences=count,batches=proofs,
                checks=digest(out/"kontroller.json"))


def closed(out,tag,data):
    require(read(out/"iz_makbuzu.json")==manifest(out,tag,data),"P601 · canlı izler")


def live(engine,text,cfg):
    start = perf_counter()
    result,trace = engine.inspect_sentence(text)
    elapsed = perf_counter()-start
    require(result["raw"]==text==engine.decode(result["input_ids"]) and result["lossless"]
            and not result["production_selected"] and result["components"]==cfg["models"]
            and result["layers"]["selector"]==cfg["selector"] and result["layers"]["rule_gate"]==cfg["gate"]
            and result["layers"]["a1"]==cfg["a1_contract_id"],"P601 · çıktı ve model kimliği")
    spans = trace["spans"]
    require(trace["candidates"].keys()=={str(i) for i,s in enumerate(spans) if s["route"]=="MORPH"}
            and result["input_ids"]==[x for s in spans for x in s["ids"]],"P601 · kabul ve ID sırası")
    for i,(s,item) in enumerate(zip(spans,result["spans"],strict=True)):
        path = item["accepted_path"]
        require((item["route"],item["start"],item["end"],item["input_ids"])==
                (s["route"],s["start"],s["end"],s["ids"]),"P601 · API ve iz")
        if path:
            require(path["key"]==s["chosen"] and s["ids"] in trace["candidates"][str(i)][path["key"]],
                    "P601 · API morfolojik yolu")
    return dict(text_sha=sha(text),seconds=elapsed,tokens=len(result["input_ids"]),**trace)


def scan(out,tag,data,tick,cfg):
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        closed(out,tag,data)
        tick("51 parti doğrulandı. Kaynak karşılaştırmasına geçiliyor")
        return
    from .motor import Engine
    from .kontrol import live_tests
    (out/"partiler").mkdir(exist_ok=True)
    engine = None
    count = reused = 0
    for panel,name,items in batches(data):
        meta = marker(tag,panel,name,items)
        if ready(out,meta):
            reused += len(items)
        else:
            if engine is None:
                tick("P571 bileşenleri ve P597 geniş bağlam seçicisi yükleniyor")
                engine = Engine()
                checks = live_tests(engine,cfg)
                save(out/"kontroller.json",dict(preparation=tag,checks=checks))
                tick(f"{len(checks)} canlı motor kontrolü geçti. DEV ve P225 ham metinleri işleniyor")
            records = []
            for doc in items:
                try:
                    prediction = live(engine,doc["text"],cfg)
                except Exception as exc:
                    raise RuntimeError(f"{name} · {doc['sentence']} · {exc}") from exc
                records.append(dict(sentence=doc["sentence"],**prediction))
            target,proof = paths(out,name)
            atomic(target,gzip.compress(pack(records).encode("utf8"),compresslevel=3,mtime=0))
            save(proof,dict(meta,sha256=digest(target)))
        count += len(items)
        tick(f"{name} · {count}/2497 cümle · önceki çalıştırmadan {reused} cümle")
    save(stamp,manifest(out,tag,data))


def predictions(out,data):
    for panel,name,items in batches(data):
        datafile,_ = paths(out,name)
        records = json.loads(gzip.decompress(datafile.read_bytes()))
        for item,z in zip(items,records,strict=True):
            require(z["sentence"]==item["sentence"] and z["text_sha"]==sha(item["text"]),name+" · sıra")
            yield panel,item,z
