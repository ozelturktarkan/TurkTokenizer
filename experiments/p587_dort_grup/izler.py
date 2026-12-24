"""P586 bağlam kolundaki her kabulü sabit P578 aday havuzunda karşılaştır."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p586_ne_ve_kalip import izler as old
from experiments.p586_ne_ve_kalip.izler import closed, signature, project, context
from .hazirla import C, RUN, POOL, prev, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,_,prior,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P586 sırası")
        base = old.views(prior,line["trace"])["baglam"]
        require(signature(base)==line["hashes"]["baglam"] and signature(prior)==line["hashes"]["p585"],
                sid+" P586 ve P585 kimlikleri")
        yield panel,doc,base,pool,n
    require(next(logs,None) is None,"Fazla P586 kaydı")


def views(base,trace):
    outputs = {"p586":base}
    for k in ARMS:
        active = {j:d["decisions"][k] for j,d in trace.items() if d["decisions"][k]["arms"]}
        outputs[k] = project(base,active,k)
    return outputs


def seal(out,tag):
    return dict(phase="P587",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,
                accepted=23708,ambiguous=16392,candidates=73014)


def inspect(text,base,pool):
    units = prepare_text(text).units
    words,soft = [],[]
    require(pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},"P578 kabul birimleri")
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]),"P21 birim sınırı")
        raw = text[u.start:u.end]
        if s["route"]=="MORPH":
            w = Word(raw,s["chosen"],tuple(s["keys"]))
            hint = w
        else:
            w = hint = Word(raw)
            if s["route"]=="BPE" and s.get("chosen") and s["chosen"] in (s.get("keys") or ()):
                hint = Word(raw,s["chosen"],tuple(s["keys"]))
        words.append(w)
        soft.append(hint)
    trace = {}
    for j,p in pool.items():
        i = int(j)
        t,s = words[i],base[i]
        ranked = {x["key"]:x["paths"] for x in p["choices"]}
        require(len(ranked)==len(p["choices"]) and sorted(ranked)==s["keys"] and
                (s["start"],s["end"])==(p["start"],p["end"]) and s["ids"] in ranked[t.key],
                j+" P586 fiziksel seçim ve P578 adayları")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right,extra_l,extra_r = ([seq[n] for n in side] for seq in (words,soft) for side in (L,R))
        d = decide(t,p,left,right,extra_l,extra_r,s.get("reason")=="P574_SHADOW")
        for arm,v in d["decisions"].items():
            if v["arms"]:
                require(not d["lock"] and v["arms"]==[arm] and v["key"]==t.key and v["alt"]!=t.key
                        and ranked[v["alt"]]==[v["ids"]] and v["ids"] not in ranked[t.key],
                        j+" "+arm+" tekil fiziksel seçim")
        trace[j] = dict(d,start=s["start"],end=s["end"],raw=t.raw,
                        left=[w.raw for w in left],right=[w.raw for w in right],
                        left_keys=[w.key for w in left],right_keys=[w.key for w in right],
                        hints_left=[w.key if not orig.key else None for w,orig in zip(extra_l,left)],
                        hints_right=[w.key if not orig.key else None for w,orig in zip(extra_r,right)])
    return trace


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P587 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = accepted = ambiguous = candidates = 0
    for panel,doc,base,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,base,pool)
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
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P587 tarama kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
