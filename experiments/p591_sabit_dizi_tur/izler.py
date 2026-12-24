"""P590 geniş seçimleri üzerinde iki kolu etiketlere erişmeden kaydet."""
import gzip
from codec_p21 import Tokenizer
from experiments.p563_uc_sistem_dev_web.hazirla import pack, sha
from context_p21 import prepare_text
from experiments.p587_dort_grup.izler import context
from experiments.p590_fiil_ve_token import izler as old
from experiments.p590_fiil_ve_token.izler import signature, closed
from .hazirla import C, RUN, prev, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import decide, Word, family


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,archive,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P590 iz sırası ve aday birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},sid+" P590 kimlikleri")
        yield panel,doc,systems["genis"],archive,pool,n
    require(next(logs,None) is None,"Fazla P590 kaydı")


def inspect(text,base,archive,pool):
    units = prepare_text(text).units
    require(archive.keys()==pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P590 kabul birimleri")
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
                and s["ids"] in paths[t.key],j+" P578 adayları ve P590 seçimi")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right,sl,sr = ([seq[n] for n in side] for seq in (words,soft) for side in (L,R))
        locked = bool(d["lock"] or d["key"]!=t.key or d["decisions"]["genis"]["arms"]
                      or s.get("reason")=="P574_SHADOW")
        ids = s["ids"]
        votes = decide(t,ids,paths,left,right,sl,sr,locked)
        peers = sorted(k for k,p in paths.items() if p==[ids])
        for arm,v in votes.items():
            if v["arms"]:
                require(not locked and v["arms"]==[arm] and v["key"]==t.key and v["alt"]!=t.key
                        and v["alt"] in peers and t.key in peers and ids
                        and v["family"]==family(t,Word(t.raw,v["alt"])),j+" eşdeğer tekil yollar")
        trace[j] = dict(key=t.key,ids=ids,raw=t.raw,start=s["start"],end=s["end"],
                        candidates=len(paths),peers=peers,locked=locked,decisions=votes)
    return trace


def choice_signature(spans):
    return sha([(s["start"],s["end"],s.get("chosen")) for s in spans])


def views(base,trace):
    result = {"p590":base}
    for arm in ARMS:
        spans = list(base)
        for j,d in trace.items():
            vote = d["decisions"][arm]
            if not vote["arms"]:
                continue
            i = int(j)
            s = base[i]
            key,alt = vote["key"],vote["alt"]
            require(not d["locked"] and vote["arms"]==[arm] and s["route"]=="MORPH"
                    and key==d["key"]==s["chosen"] and key!=alt and s["ids"]==d["ids"] and s["ids"]
                    and {key,alt}<=set(d["peers"]) and alt in s["keys"]
                    and (d["start"],d["end"])==(s["start"],s["end"])
                    and vote["family"] and vote["family"]==family(Word(d["raw"],key),Word(d["raw"],alt)),
                    j+" sabit dizi ve tür kararı")
            # Deneysel okuma değişir. Olasılıklar ve geçmiş karar gerekçeleri tabana aittir.
            spans[i] = dict(s,chosen=alt)
        result[arm] = spans
    return result


def seal(out,tag):
    return dict(phase="P591",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
                ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P591 kapalı kararlar")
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
        require(len(set(hashes.values()))==1,sid+" token, sınır ve yönlendirme korunmalı")
        slots += n
        accepted += len(trace)
        ambiguous += sum(x["candidates"]>1 for x in trace.values())
        candidates += sum(x["candidates"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes,choice_hashes=choices))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P591 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
