"""Yalnız kapalı aday izlerinden iki kol üret. Kaynak etiketleri ölçüme kadar açılmaz."""
import gzip
from codec_p21 import Tokenizer
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p587_dort_grup import izler as old
from experiments.p587_dort_grup.izler import signature, project, closed
from .hazirla import C, RUN, prev, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import Word, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P587 iz sırası ve kabul birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},
                sid+" P586 bağlam ve P587 iki kol")
        yield panel, doc, systems, line["trace"], pool, n
    require(next(logs,None) is None,"Fazla P587 kaydı")


def neighbors(d,side):
    # Bağlam P587 kararı öncesinde sabittir. BPE ipucunu kabulden ayrı tut.
    words = []
    hints = []
    for raw,key,hint in zip(d[side],d[side+"_keys"],d["hints_"+side],strict=True):
        require(not (key and hint), "Komşu hem kabul hem BPE olamaz")
        words.append(Word(raw,key or hint))
        hints.append(bool(hint))
    return words, bool(hints and hints[0])


def inspect(text,systems,archive,pool):
    base, prior = systems["ipucu"],systems["p586"]
    trace = {}
    for j,d in archive.items():
        i = int(j)
        s, b = base[i],prior[i]
        raw = text[s["start"]:s["end"]]
        require(raw==d["raw"] and s["route"]=="MORPH",j+" kabul konumu")
        if Word(raw).form!="ile":
            continue
        paths = {z["key"]:z["paths"] for z in pool[j]["choices"]}
        require(paths=={z["key"]:z["paths"] for z in d["scores"]} and sorted(paths)==s["keys"]==b["keys"]
                and d["key"]==b["chosen"] and s["ids"] in paths[s["chosen"]] and b["ids"] in paths[b["chosen"]],
                j+" P578, P586 ve P587 adayları")
        left, hl = neighbors(d,"left")
        right, hr = neighbors(d,"right")
        info = decide(Word(raw,s["chosen"]), Word(raw,b["chosen"]), left,right,hl,hr,paths,b["ids"],d["lock"])
        for arm,v in info["decisions"].items():
            if v["arms"]:
                require(v["arms"]==[arm] and d["decisions"]["ipucu"]["arms"]==["ipucu"]
                        and (v["alt"],v["ids"])==(b["chosen"],b["ids"])
                        and paths[v["alt"]]==[v["ids"]] and v["ids"]!=s["ids"]
                        and not d["lock"],j+" tekil geri dönüş")
        trace[j] = dict(info,raw=raw,start=s["start"],end=s["end"],key=s["chosen"],
                        prior=b["chosen"],prior_ids=b["ids"],paths=paths,
                        left=d["left"],right=d["right"],left_keys=d["left_keys"],right_keys=d["right_keys"],
                        hints_left=d["hints_left"],hints_right=d["hints_right"])
    return trace


def views(base,trace):
    result = {"p587":base}
    for arm in ARMS:
        active = {j:v["decisions"][arm] for j,v in trace.items() if v["decisions"][arm]["arms"]}
        result[arm] = project(base,active,arm)
        for j in active:
            i = int(j)
            require(result[arm][i]["ids"]==trace[j]["prior_ids"] and
                    result[arm][i]["chosen"]==trace[j]["prior"],j+" P586 yolu")
    return result


def seal(out,tag):
    return dict(phase="P588",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
                focus_accepted=106,candidates=424)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P588 kapalı kararlar")
        tick("Kapalı kararlar doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = accepted = targets = candidates = 0
    for panel,doc,systems,archive,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,systems,archive,pool)
        hashes = {}
        for k,spans in views(systems["ipucu"],trace).items():
            hashes[k] = signature(spans)
            if k in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+k+" geri çözüm")
        slots += n
        accepted += len(archive)
        targets += len(trace)
        candidates += sum(len(x["paths"]) for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {targets}/106 kabul edilmiş ile · {candidates}/424 aday")
    require((len(lines),slots,accepted,targets,candidates)==(2497,28065,23708,106,424),"P588 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
