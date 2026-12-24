"""P591 geniş seçimleri üzerinde iki kolu etiketlere erişmeden kaydet."""
import gzip
from codec_p21 import Tokenizer
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from context_p21 import prepare_text
from experiments.p587_dort_grup.izler import context
from experiments.p591_sabit_dizi_tur import izler as old
from experiments.p591_sabit_dizi_tur.izler import signature, closed, choice_signature
from experiments.p590_fiil_ve_token.izler import project
from .hazirla import C, RUN, prev, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import decide, Word, bind_pairs, PAIR_LOCK


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,archive,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P591 iz sırası ve aday birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},sid+" P591 kimlikleri")
        require(line["choice_hashes"]=={k:choice_signature(v) for k,v in systems.items()},
                sid+" P591 kapalı morfolojik seçimler")
        yield panel,doc,systems["genis"],archive,pool,n
    require(next(logs,None) is None,"Fazla P591 kaydı")


def inspect(text,base,archive,pool):
    units = prepare_text(text).units
    require(archive.keys()==pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P591 kabul birimleri")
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
                and s["ids"] in paths[t.key],j+" P578 adayları ve P591 seçimi")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right,sl,sr = ([seq[n] for n in side] for seq in (words,soft) for side in (L,R))
        lock = d["lock"]
        if d["key"]!=t.key or d["decisions"]["genis"]["arms"] or s.get("reason")=="P574_SHADOW":
            lock = "önceki müdahale sabit"
        peers = [n for n in L[:1]+R[:1] if t.form and words[n].form==t.form]
        if peers and not lock:
            lock = PAIR_LOCK
        peer = str(peers[0]) if len(peers)==1 else ""
        votes = decide(t,s["ids"],paths,left,right,sl,sr,lock)
        for arm,v in votes.items():
            if v["arms"]:
                require((not lock or lock==PAIR_LOCK and v["family"]=="repeats")
                        and v["arms"]==[arm] and v["key"]==t.key and v["alt"]!=t.key
                        and paths[v["alt"]]==[v["ids"]] and v["ids"] and v["ids"]!=s["ids"]
                        and all(v["ids"] not in seq for k,seq in paths.items() if k!=v["alt"]),
                        j+" ayrık tekil aday")
        trace[j] = dict(key=t.key,ids=s["ids"],raw=t.raw,start=s["start"],end=s["end"],
                        candidates=len(paths),lock=lock,peer=peer,decisions=votes)
    bind_pairs(trace)
    return trace


def views(base,trace):
    result = {"p591":base}
    for arm in ARMS:
        active = {j:d["decisions"][arm] for j,d in trace.items() if d["decisions"][arm]["arms"]}
        for j,v in active.items():
            d,s = trace[j],base[int(j)]
            require(d["key"]==s["chosen"] and d["ids"]==s["ids"] and v["arms"]==[arm]
                    and (d["start"],d["end"])==(s["start"],s["end"]),j+" seçim kimliği")
            if v["family"]=="repeats":
                peer = v["partner"]
                require(d["lock"]==PAIR_LOCK and d["peer"]==peer and peer in active and j!=peer
                        and active[peer]["partner"]==j and active[peer]["alt"]==v["alt"],
                        j+" eşli ikileme")
            else:
                require(not d["lock"] and not v["partner"],j+" önceki karar")
        result[arm] = project(base,active,arm)
    return result


def seal(out,tag):
    return dict(phase="P592",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
                ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P592 kapalı kararlar")
        tick("Kapalı kararlar doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    lines = []
    slots = accepted = ambiguous = candidates = 0
    for panel,doc,base,archive,pool,n in batches(data):
        sid,text = doc["sentence"],doc["text"]
        trace = inspect(text,base,archive,pool)
        hashes,choices = {},{}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            choices[arm] = choice_signature(spans)
            if arm in ARMS:
                require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
                changed = any(d["decisions"][arm]["arms"] for d in trace.values())
                require((hashes[arm]!=hashes["p591"])==changed==(choices[arm]!=choices["p591"]),
                        sid+" dizi, seçim ve iz karşılaştırması")
        slots += n
        accepted += len(trace)
        ambiguous += sum(x["candidates"]>1 for x in trace.values())
        candidates += sum(x["candidates"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes,choice_hashes=choices))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P592 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
