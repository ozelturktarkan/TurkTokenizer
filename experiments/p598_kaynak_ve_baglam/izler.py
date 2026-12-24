"""P597 genişten başlayarak iki gölge kolu kaynak etiketleri açılmadan kaydet."""
import gzip
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p567_dort_grup_kabul.izler import Physical
from experiments.p587_dort_grup.izler import context
from experiments.p597_coklu_fiziksel_yol import izler as old
from experiments.p597_coklu_fiziksel_yol.izler import signature, choice_signature, closed, representatives
from .hazirla import C, RUN, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import Word, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,_,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P597 iz sırası ve aday birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},sid+" P597 kimlikleri")
        require(line["choice_hashes"]=={k:choice_signature(v) for k,v in systems.items()},
                sid+" P597 kapalı morfolojik seçimler")
        yield panel,doc,systems["genis"],line["trace"],pool,n
    require(next(logs,None) is None,"Fazla P597 kaydı")


def inspect(text,base,archive,pool,physical,cache):
    units = prepare_text(text).units
    require(archive.keys()==pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P597 kabul birimleri")
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 sınırları")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    trace = {}
    for j,d in archive.items():
        i = int(j)
        t,s = words[i],base[i]
        choices = pool[j]["choices"]
        paths = {x["key"]:x["paths"] for x in choices}
        require(d["raw"]==t.raw and (d["start"],d["end"])==(s["start"],s["end"])
                and len(choices)==len(paths)==d["candidates"] and sorted(paths)==s["keys"]
                and s["ids"] in paths[t.key],j+" P578 adayları ve P597 seçimi")
        lock = d["lock"]
        if "genis" in d["arms"] or d["key"]!=t.key or s.get("reason") in {"P574_SHADOW","P597_SHADOW"}:
            lock = "önceki müdahale sabit"
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        evidence,votes = decide(t,paths,left,right,lock)
        if any(len(v)>1 for v in paths.values()):
            reps = representatives(physical,cache,t.raw,s,paths)
        else:
            reps = {k:v[0] for k,v in paths.items() if v}
        for arm,v in votes.items():
            if v["ids"]:
                require(v["ids"]==reps[v["alt"]] and paths[v["alt"]]==[v["ids"]]
                        and all(v["ids"] not in vv for k,vv in paths.items() if k!=v["alt"]),
                        t.raw+" değişiklik yolu")
        trace[j] = dict(key=t.key,ids=s["ids"],raw=t.raw,start=s["start"],end=s["end"],
                        candidates=len(paths),lock=lock,representatives=reps,
                        left=[[w.raw,w.key] for w in left] if len(paths)>1 else [],
                        right=[[w.raw,w.key] for w in right] if len(paths)>1 else [],
                        evidence=evidence,decisions=votes)
    return trace


def views(base,trace):
    result = {"p597":base}
    for arm in ARMS:
        spans = list(base)
        for j,d in trace.items():
            v = d["decisions"][arm]
            if not v["ids"]:
                continue
            i = int(j)
            s,k,ids = base[i],v["alt"],v["ids"]
            require(not d["lock"] and v["level"]>=(3 if arm=="dar" else 2) and
                    v["winners"]==[k] and v["mode"]=="kişi düzeltmesi" and
                    d["key"]==s["chosen"]!=k and k in s["keys"] and s["route"]=="MORPH"
                    and d["ids"]==s["ids"]!=ids and ids==d["representatives"][k] and
                    (d["start"],d["end"])==(s["start"],s["end"]),j+" gölge seçim")
            spans[i] = dict(s,chosen=k,chosen_ids=ids,ids=ids,reason="P598_SHADOW",prob=None,risk=None)
        result[arm] = spans
    return result


def seal(out,tag):
    return dict(phase="P598",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                pool=digest(POOL/"izler.jsonl.gz"),hash=digest(out/"izler.jsonl.gz"),
                sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P598 kapalı kararlar")
        tick("Kapalı kararlar doğrulandı. Ölçümden devam")
        return
    physical,cache = Physical(),{}
    lines = []
    slots = accepted = ambiguous = candidates = 0
    for panel,doc,base,archive,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,base,archive,pool,physical,cache)
        hashes,choices = {},{}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            choices[arm] = choice_signature(spans)
            require(physical.codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
            if arm in ARMS:
                changed = any(d["decisions"][arm]["ids"] for d in trace.values())
                require((hashes[arm]!=hashes["p597"])==changed==(choices[arm]!=choices["p597"]),
                        sid+" dizi, seçim ve iz karşılaştırması")
        slots += n
        accepted += len(trace)
        ambiguous += sum(x["candidates"]>1 for x in trace.values())
        candidates += sum(x["candidates"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes,choice_hashes=choices))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P598 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
