"""P581 koşul kolunu kur. Eşit puanlı adayları etiketleri açmadan karşılaştır."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p581_yuklem_ve_kosul import izler as old
from experiments.p581_yuklem_ve_kosul.izler import closed, signature, project, context
from .hazirla import C, RUN, POOL, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decide


def batches(data):
    saved = stream(RUN/"izler.jsonl.gz")
    candidates = stream(POOL/"izler.jsonl.gz")
    for panel,doc,prior,_,n in old.batches(data):
        line,pool = next(saved),next(candidates)
        sid = doc["sentence"]
        require(all((x["panel"],x["sentence"])==(panel,sid) for x in (line,pool)),sid+" kayıt sırası")
        base = old.views(prior,line["trace"])["kosul"]
        require(signature(base)==line["hashes"]["kosul"],sid+" P581 kimlikleri")
        yield panel,doc,base,pool["trace"],n
    require(next(saved,None) is None and next(candidates,None) is None,"Fazla P581 veya P578 kaydı")


def views(base,trace):
    return {"kosul":base, **{k:project(base,trace,k) for k in ARMS}}


def seal(out,tag):
    return dict(phase="P582",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                pool=digest(POOL/"izler.jsonl.gz"),hash=digest(out/"izler.jsonl.gz"),
                sentences=2497,slots=28065,accepted=23708,canonical=73014)


def inspect(text,base,pool):
    require(pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},"P581 kabul birimleri")
    pending = {}
    for j,v in pool.items():
        s = base[int(j)]
        require((s["start"],s["end"])==(v["start"],v["end"]) and
                sorted(x["key"] for x in v["choices"])==s["keys"], j+" aday ve aralık")
        if v["tied"]<2:
            continue
        require(not v["arms"] and
                (s["chosen"],s["ids"])==(v["key"],v["base_ids"]), j+" eşitlik tabanı")
        pending[j] = v
    if not pending:
        return {}
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]), "P21 birim sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    trace = {}
    for j,v in pending.items():
        i = int(j)
        t = words[i]
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        ranked = {x["key"]:x for x in v["choices"]}
        require(len(ranked)==len(t.keys) and v["base_ids"] in ranked[t.key]["paths"], j+" P581 fiziksel yol")
        repeated = any(side and side[0].form==t.form for side in (left,right))
        lock = "önceki ek seçim sabit" if v["protected"] else "bitişik ikileme ayrı kontrol" if repeated else ""
        require(v["why"]==(lock or "eşit kanıt"), j+" P578 tekrar ve önceki seçim")
        d = decide(t,v["choices"],left,right,lock)
        require(d["tied"]==v["tied"] and d["level"]==v["grade"],j+" P578 eşitliği")
        if d["arms"]:
            best = ranked[d["alt"]]
            require(best["grade"]==v["grade"] and best["paths"]==[d["ids"]] and d["stable"]
                    and d["ids"] not in ranked[t.key]["paths"] and d["alt"]!=t.key,j+" seçim sınırı")
        trace[j] = dict(d,start=v["start"],end=v["end"],key=t.key,
                        left=[w.raw for w in left],right=[w.raw for w in right])
    return trace


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P582 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = accepted = canonical = ties = 0
    for panel,doc,base,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,base,pool)
        hashes = {}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
        slots += n
        accepted += len(pool)
        canonical += sum(len(x["choices"]) for x in pool.values())
        ties += len(trace)
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {canonical} aday · {ties} eşitlik")
    require((len(lines),slots,accepted,canonical)==(2497,28065,23708,73014),"P582 tarama kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
