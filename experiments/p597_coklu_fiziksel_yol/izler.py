"""P596 genişten başlayarak iki gölge kolu kaynak etiketleri açılmadan kaydet."""
import gzip
import json
from candidates_p21 import encodable, encode_path
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack, sha
from experiments.p567_dort_grup_kabul.izler import Physical
from experiments.p587_dort_grup.izler import context
from experiments.p596_iyelik_ve_yuklem import izler as old
from experiments.p596_iyelik_ve_yuklem.izler import signature, choice_signature, closed
from .hazirla import C, RUN, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import Word, decide


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,_,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P596 iz sırası ve aday birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},sid+" P596 kimlikleri")
        require(line["choice_hashes"]=={k:choice_signature(v) for k,v in systems.items()},
                sid+" P596 kapalı morfolojik seçimler")
        yield panel,doc,systems["genis"],line["trace"],pool,n
    require(next(logs,None) is None,"Fazla P596 kaydı")


def preference(parts):
    # path_ranker_p21.Ranker.choose kodlanabilen yollar arasında bu sırayı kullanır.
    return json.dumps(parts,sort_keys=True,ensure_ascii=False)


def representatives(physical,cache,raw,span,paths):
    """P578 dizileri sıralanmış olduğundan ilk ID'yi almak P21 tercihini vermez."""
    stamp = (raw,span["physical_order"])
    if stamp not in cache:
        native = physical.engine.candidates(raw)
        items = native["paths"]
        require(native["search_complete"] and
                sha([(p["key"],p["parts"]) for p in items])==stamp[1],raw+" P21 sıra kimliği")
        rank,grouped = {},{}
        for p in items:
            key = p["key"]
            group = grouped.setdefault(key,set())
            if not encodable(p,physical.codec):
                continue
            ids = list(map(int,encode_path(p,physical.codec,raw)))
            require(ids and all(0<=x<345127 for x in ids) and physical.codec.decode(ids)==raw,
                    raw+" yol geri çözümü")
            group.add(tuple(ids))
            code = preference(p.get("parts",[]))
            if key not in rank or code>rank[key][0]:
                rank[key] = (code,ids)
        cache[stamp] = ({k:[list(x) for x in sorted(s)] for k,s in grouped.items()},
                        {k:z[1] for k,z in rank.items()})
    original,reps = cache[stamp]
    require(original==paths,raw+" P578 ve P21 yol kümeleri")
    return reps


def inspect(text,base,archive,pool,physical,cache):
    units = prepare_text(text).units
    require(archive.keys()==pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P596 kabul birimleri")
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
                and s["ids"] in paths[t.key],j+" P578 adayları ve P596 seçimi")
        lock = d["lock"]
        if d["decisions"]["genis"]["arms"] or d["key"]!=t.key or s.get("reason")=="P574_SHADOW":
            lock = "önceki müdahale sabit"
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        proof = decide(t,paths,left,right,lock)
        alt = proof["alt"]
        reps = {}
        if alt:
            reps = representatives(physical,cache,t.raw,s,paths)
            require(alt in reps and reps[alt] in paths[alt],t.raw+" önerilen yol")
            # Aynı ID farklı çözümlemelere açılabiliyorsa bu deneyde seçim değiştirme.
            if any(reps[alt] in paths[k] for k in paths if k!=alt):
                proof.update(arms=[],reason="temsilci dizi başka bir adayla ortak")
        trace[j] = dict(key=t.key,ids=s["ids"],raw=t.raw,start=s["start"],end=s["end"],
                        candidates=len(paths),lock=lock,representatives=reps,
                        left=[[w.raw,w.key] for w in left] if alt else [],
                        right=[[w.raw,w.key] for w in right] if alt else [],**proof)
    return trace


def views(base,trace):
    result = {"p596":base}
    for arm in ARMS:
        spans = list(base)
        for j,d in trace.items():
            if arm not in d["arms"]:
                continue
            i = int(j)
            s,k = base[i],d["alt"]
            ids = d["representatives"][k]
            require(not d["lock"] and d["level"]>=(2 if arm=="dar" else 1) and
                    d["key"]==s["chosen"]!=k and k in s["keys"] and s["route"]=="MORPH"
                    and d["ids"]==s["ids"]!=ids and ids and
                    (d["start"],d["end"])==(s["start"],s["end"]),j+" gölge seçim")
            spans[i] = dict(s,chosen=k,chosen_ids=ids,ids=ids,reason="P597_SHADOW",prob=None,risk=None)
        result[arm] = spans
    return result


def seal(out,tag):
    return dict(phase="P597",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                pool=digest(POOL/"izler.jsonl.gz"),hash=digest(out/"izler.jsonl.gz"),
                sentences=2497,slots=28065,accepted=23708,ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P597 kapalı kararlar")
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
                changed = any(arm in d["arms"] for d in trace.values())
                require((hashes[arm]!=hashes["p596"])==changed==(choices[arm]!=choices["p596"]),
                        sid+" dizi, seçim ve iz karşılaştırması")
        slots += n
        accepted += len(trace)
        ambiguous += sum(x["candidates"]>1 for x in trace.values())
        candidates += sum(x["candidates"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes,choice_hashes=choices))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P597 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
