"""P597 genişten başla, P598 kişi önerilerini yeniden hesapla ve işlevden ayrı izle."""
import gzip
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p598_kaynak_ve_baglam import izler as trial
from experiments.p598_kaynak_ve_baglam.izler import (
    batches, Physical, signature, choice_signature, closed
)
from .hazirla import C, RUN, LOSS, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import Word, separate


def inspect(text,base,archive,pool,physical,cache):
    trace = trial.inspect(text,base,archive,pool,physical,cache)
    replay = trial.views(base,trace)
    for j,d in trace.items():
        t = Word(d["raw"],d["key"])
        left,right = ([Word(*q) for q in d[k]] for k in ("left","right"))
        paths = {x["key"]:x["paths"] for x in pool[j]["choices"]}
        d["decisions"] = separate(t,paths,left,right,d["decisions"])
    return trace,replay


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
            spans[i] = dict(s,chosen=k,chosen_ids=ids,ids=ids,reason="P599_SHADOW",prob=None,risk=None)
        result[arm] = spans
    return result


def seal(out,tag):
    return dict(phase="P599",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                loss=digest(LOSS/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),hash=digest(out/"izler.jsonl.gz"),
                sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P599 kapalı kararlar")
        tick("Kapalı kararlar doğrulandı. Ölçümden devam")
        return
    physical,cache = Physical(),{}
    lines = []
    old_logs = stream(LOSS/"izler.jsonl.gz")
    slots = accepted = ambiguous = candidates = 0
    for panel,doc,base,archive,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace,replay = inspect(text,base,archive,pool,physical,cache)
        # Kayıtlı P598 kararları sadece yeniden üretim kontrolünde kullanılır.
        prior = next(old_logs)
        require((prior["panel"],prior["sentence"])==(panel,sid) and prior["trace"].keys()==trace.keys()
                and prior["hashes"]=={k:signature(v) for k,v in replay.items()}
                and prior["choice_hashes"]=={k:choice_signature(v) for k,v in replay.items()},
                sid+" P598 karşılaştırma kimliği")
        for j,d in trace.items():
            for arm in ARMS:
                x = prior["trace"][j]["decisions"][arm]
                y = d["decisions"][arm]
                require(y["prior_ids"]==x["ids"] and y["prior_mode"]==x["mode"]
                        and all(y[f]==x[f] for f in ("alt","level","owner","winners")),
                        sid+" önceki kişi kararı")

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
    require(next(old_logs,None) is None,"Fazla P598 kaydı")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P599 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
