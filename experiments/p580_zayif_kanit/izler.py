"""P579 bağlamını kur ve P578'deki düşük kanıtlı tek liderleri kaynaktan bağımsız incele."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p578_tum_adaylar.kural import evidence as prior_grade
from experiments.p579_baglam_ve_koruma import izler as old
from experiments.p579_baglam_ve_koruma.izler import closed, signature, project, context
from .hazirla import C, RUN, POOL, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decision


def batches(data):
    saved = stream(RUN / "izler.jsonl.gz")
    for panel, doc, start, n in old.batches(data):
        line = next(saved)
        sid = doc["sentence"]
        require((line["panel"],line["sentence"]) == (panel,sid), sid+" P579 sıra")
        base = old.views(start,line["trace"])["baglam"]
        require(signature(base) == line["hashes"]["baglam"], sid+" P579 bağlam kimlikleri")
        yield panel, doc, base, n
    require(next(saved,None) is None, "Fazla P579 kaydı")


def views(base, trace):
    return {"baglam":base, **{k:project(base,trace,k) for k in ARMS}}


def seal(out, tag):
    return dict(phase="P580", preparation=tag, source=digest(RUN / "izler.jsonl.gz"),
                pool=digest(POOL / "izler.jsonl.gz"), hash=digest(out / "izler.jsonl.gz"),
                sentences=2497, slots=28065, accepted=23708, canonical=73014)


def inspect(text, base, pool):
    require(pool.keys()=={str(i) for i,s in enumerate(base) if s["route"]=="MORPH"}, "P579 kabul kapsamı")
    pending = {}
    for j,v in pool.items():
        s = base[int(j)]
        require((s["start"],s["end"]) == (v["start"],v["end"]) and
                sorted(x["key"] for x in v["choices"]) == s["keys"], j+" aday sınırı")
        if (v["grade"],v["tied"],v["base_grade"]) != (1,1,0) or v["protected"]:
            continue
        require(not v["arms"] and (s["chosen"],s["ids"]) == (v["key"],v["base_ids"]),
                j+" zayıf aday tabanı")
        pending[j] = v
    if not pending:
        return {}
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind)==(s["start"],s["end"],s["kind"]), "P21 metin sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    trace = {}
    for j,v in pending.items():
        i = int(j)
        u,t = units[i],words[i]
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        if any(side and side[0].form == t.form for side in (left,right)):
            continue
        choices = v["choices"]
        top = [c for c in choices if c["grade"] == 1]
        require(len(top)==1 and max(c["grade"] for c in choices)==1 and top[0]["key"] != t.key,
                j+" kayıtlı tek lider")
        best = top[0]
        current = next(x for x in choices if x["key"]==t.key)
        require(base[i]["ids"] in current["paths"],j+" taban fiziksel yol")
        q = Word(t.raw,best["key"],t.keys)
        d = decision(t,q,left,right,text[:u.start],text[u.end:],best["paths"],current["paths"])
        # P579'da değişmiş bir komşu eski sıralamayı etkilediyse seçimi ertele.
        grades = {k:prior_grade(t,k,left,right)[0] for k in t.keys}
        stable = grades[q.key]==1 and all(value==0 for k,value in grades.items() if k!=q.key)
        if not stable:
            d.update(arms=[],mode="sıralama değişti")
        require(not d["arms"] or (stable and d["ids"] and not d["same_ids"] and
                                  d["ids"]!=base[i]["ids"]),j+" fiziksel ayrım")
        trace[j] = dict(d,start=u.start,end=u.end,key=t.key,alt=q.key,stable=stable,
                        previous=best["reason"],left=[w.raw for w in left],right=[w.raw for w in right])
    return trace


def scan(out, tag, data, tick):
    closed(C,read(C / "receipt.json")["preparation"],data)
    stamp = out / "iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp)==seal(out,tag), "P580 kapalı kararlar")
        tick("Kayıtlı izler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    prior = stream(POOL / "izler.jsonl.gz")
    lines = []
    slots = accepted = canonical = weak = 0
    for panel,doc,base,n in batches(data):
        line = next(prior)
        sid,text = doc["sentence"],doc["text"]
        require((line["panel"],line["sentence"])==(panel,sid),sid+" P578 sıra")
        pool = line["trace"]
        trace = inspect(text,base,pool)
        hashes = {}
        for arm, spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            require(codec.decode([i for s in spans for i in s["ids"]])==text,sid+" "+arm+" geri çözüm")
        slots += n
        accepted += len(pool)
        canonical += sum(len(v["choices"]) for v in pool.values())
        weak += len(trace)
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {canonical} aday · {weak} tek lider")
    require(next(prior,None) is None and (len(lines),slots,accepted,canonical)==(2497,28065,23708,73014),
            "P580 tarama kapsamı")
    atomic(out / "izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
