"""P594 geniş seçimleri üzerinde iki kolu etiketlere erişmeden kaydet."""
import gzip
from codec_p21 import Tokenizer
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from context_p21 import prepare_text
from experiments.p587_dort_grup.izler import context
from experiments.p594_karsit_baglam import izler as old
from experiments.p594_karsit_baglam.izler import signature, closed, choice_signature, across
from experiments.p590_fiil_ve_token.izler import project
from .hazirla import C, RUN, prev, POOL, ARMS, read, save, digest, atomic, require, stream
from .kural import decide, Word, admitted


def batches(data):
    logs = stream(RUN/"izler.jsonl.gz")
    for panel,doc,prior,archive,pool,n in old.batches(data):
        line = next(logs)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"])==(panel,sid) and line["trace"].keys()==pool.keys(),
                sid+" P594 iz sırası ve aday birimleri")
        systems = old.views(prior,line["trace"])
        require(line["hashes"]=={k:signature(v) for k,v in systems.items()},sid+" P594 kimlikleri")
        require(line["choice_hashes"]=={k:choice_signature(v) for k,v in systems.items()},
                sid+" P594 kapalı morfolojik seçimler")
        merged = {j:dict(d,base_lock=line["trace"][j]["lock"],
                         applied=line["trace"][j]["decisions"]["genis"]["arms"],
                         original=prior[int(j)]["chosen"],original_ids=prior[int(j)]["ids"]) for j,d in archive.items()}
        yield panel,doc,systems["genis"],merged,pool,n
    require(next(logs,None) is None,"Fazla P594 kaydı")


def inspect(text,base,archive,pool):
    units = prepare_text(text).units
    require(archive.keys()==pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"},
            "P594 kabul birimleri")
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
    # Önceki önerilerin yeniden elde edilmesini ana panelden bağımsız izle.
    old_words,old_soft = words.copy(),soft.copy()
    for j,d in archive.items():
        i = int(j)
        if d["applied"]:
            old_words[i] = old_soft[i] = Word(words[i].raw,d["original"])
    trace = {}
    for j,d in archive.items():
        i = int(j)
        t,s = words[i],base[i]
        paths = {x["key"]:x["paths"] for x in pool[j]["choices"]}
        require(d["raw"]==t.raw and (d["start"],d["end"])==(s["start"],s["end"])
                and paths=={z["key"]:z["paths"] for z in d["scores"]} and sorted(paths)==s["keys"]
                and s["ids"] in paths[t.key],j+" P578 adayları ve P594 seçimi")
        L,R = (context(units,words,i,step) for step in (-1,1))
        left,right,sl,sr = ([seq[n] for n in side] for seq in (words,soft) for side in (L,R))
        lock = d["base_lock"]
        if d["applied"] or d["key"]!=t.key or s.get("reason")=="P574_SHADOW":
            lock = "önceki müdahale sabit"
        before,after = across(units,words,L,-1),across(units,words,R,1)
        votes,proof = decide(t,s["ids"],paths,left,right,sl,sr,lock,before,after)
        for arm,v in votes.items():
            if v["arms"]:
                require(not lock and v["arms"]==[arm] and v["key"]==t.key and v["alt"]!=t.key
                        and v["strength"]>0 and v["alt"] in proof
                        and paths[v["alt"]]==[v["ids"]] and v["ids"] and v["ids"]!=s["ids"]
                        and admitted(t,s["ids"],paths,arm,v),j+" tekil aday ve ek zinciri")
        trace[j] = dict(key=t.key,ids=s["ids"],raw=t.raw,start=s["start"],end=s["end"],
                        candidates=len(paths),lock=lock,decisions=votes,evidence=proof,
                        before=[w.raw for w in before] if proof else [],
                        after=[w.raw for w in after] if proof else [])
        if d["applied"]:
            old_t = old_words[i]
            require(not d["base_lock"] and old_t.key!=t.key and d["original_ids"] in paths[old_t.key],
                    j+" P593 önceki karar")
            sides = [[seq[n] for n in side] for seq in (old_words,old_soft) for side in (L,R)]
            reranked,_ = decide(old_t,d["original_ids"],paths,*sides,"",
                                across(units,old_words,L,-1),across(units,old_words,R,1))
            trace[j]["replay"] = dict(start=old_t.key,ids=d["original_ids"],votes=reranked)
    return trace


def views(base,trace):
    result = {"p594":base}
    for arm in ARMS:
        active = {j:d["decisions"][arm] for j,d in trace.items() if d["decisions"][arm]["arms"]}
        for j,v in active.items():
            d,s = trace[j],base[int(j)]
            require(d["key"]==s["chosen"] and d["ids"]==s["ids"] and v["arms"]==[arm]
                    and (d["start"],d["end"])==(s["start"],s["end"]),j+" seçim kimliği")
            require(not d["lock"] and v["strength"]>0 and v["mode"]=="öneri"
                    and d["evidence"][v["alt"]][int(v["hint"])][0]==v["strength"],
                    j+" müdahale denetimi")
        result[arm] = project(base,active,arm)
    return result


def seal(out,tag):
    return dict(phase="P595",preparation=tag,source=digest(RUN/"izler.jsonl.gz"),
                reference=digest(prev.RUN/"izler.jsonl.gz"),pool=digest(POOL/"izler.jsonl.gz"),
                hash=digest(out/"izler.jsonl.gz"),sentences=2497,slots=28065,accepted=23708,
                ambiguous=16392,candidates=73014)


def scan(out,tag,data,tick):
    closed(C,read(C/"receipt.json")["preparation"],data)
    stamp = out/"iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag),"P595 kapalı kararlar")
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
                require((hashes[arm]!=hashes["p594"])==changed==(choices[arm]!=choices["p594"]),
                        sid+" dizi, seçim ve iz karşılaştırması")
        slots += n
        accepted += len(trace)
        ambiguous += sum(x["candidates"]>1 for x in trace.values())
        candidates += sum(x["candidates"] for x in trace.values())
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes,choice_hashes=choices))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {accepted}/23708 kabul · {candidates}/73014 aday")
    require((len(lines),slots,accepted,ambiguous,candidates)==(2497,28065,23708,16392,73014),"P595 iz kapsamı")
    atomic(out/"izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),compresslevel=3,mtime=0))
    save(stamp,seal(out,tag))
