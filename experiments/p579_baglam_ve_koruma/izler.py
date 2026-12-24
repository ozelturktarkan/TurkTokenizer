"""P578 kapalı aday izleriyle P577 seçimlerini doğrula, ayrı kopyaları kaydet."""
import gzip
from codec_p21 import Tokenizer
from context_p21 import prepare_text
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p578_tum_adaylar.izler import batches, closed, signature, project, context
from .hazirla import RUN, C, require, digest, read, save, stream, atomic
from .kural import Word, ARMS, decide


def seal(out, tag):
    return dict(phase="P579", preparation=tag, source=digest(RUN / "izler.jsonl.gz"),
                hash=digest(out / "izler.jsonl.gz"), sentences=2497, slots=28065,
                accepted=23708, canonical=73014, proposals=23)


def views(base, trace):
    return {"ek":base, "genis":project(base, trace, "genis"),
            **{k:project(base, trace, k) for k in ARMS}}


def inspect(text, base, prior):
    # Kayıtlı P578 geniş koluna itiraz etme deneyi. Yeni bir öneri üretilmez.
    require(prior.keys() == {str(i) for i,s in enumerate(base) if s["route"] == "MORPH"},
            "P578 kabul kapsamı")
    proposals = {}
    for j,v in prior.items():
        s = base[int(j)]
        require((s["start"],s["end"],s["chosen"],s["ids"]) ==
                (v["start"],v["end"],v["key"],v["base_ids"])
                and sorted(c["key"] for c in v["choices"]) == s["keys"], j+" P578 aday hizası")
        if "genis" in v["arms"]:
            alt = [c for c in v["choices"] if c["key"] == v["alt"]]
            require(len(alt)==1 and alt[0]["paths"] == [v["ids"]] and not v["protected"]
                    and v["ids"] and v["ids"] != s["ids"], j+" tek fiziksel yol")
            proposals[j] = v
    if not proposals:
        return {}
    units = prepare_text(text).units
    words = []
    for u,s in zip(units,base,strict=True):
        require((u.start,u.end,u.kind) == (s["start"],s["end"],s["kind"]), "P21 metin sınırı")
        raw = text[u.start:u.end]
        words.append(Word(raw,s["chosen"],tuple(s["keys"])) if s["route"]=="MORPH" else Word(raw))
    trace = {}
    for j,v in proposals.items():
        i = int(j)
        u = units[i]
        left,right = ([words[n] for n in context(units,words,i,step)] for step in (-1,1))
        d = decide(v["key"], v["alt"], left, right, text[:u.start], text[u.end:])
        require(set(d["arms"]) <= set(ARMS), j+" P579 kol kimliği")
        trace[j] = dict(d, start=u.start, end=u.end, key=v["key"], alt=v["alt"], ids=v["ids"],
                        arms=["genis",*d["arms"]], prior_reason=v["why"],
                        left=[w.raw for w in left], right=[w.raw for w in right])
    return trace


def scan(out, tag, data, tick):
    closed(C, read(C / "receipt.json")["preparation"], data)
    stamp = out / "iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp) == seal(out,tag), "P579 kapalı kararlar")
        tick("İzler doğrulandı. Ölçümden devam")
        return
    codec = Tokenizer()
    saved = stream(RUN / "izler.jsonl.gz")
    lines = []
    slots = accepted = canonical = proposed = 0
    for panel,doc,base,n in batches(data):
        line = next(saved)
        sid, text = doc["sentence"], doc["text"]
        require((line["panel"],line["sentence"]) == (panel,sid), sid+" P578 sıra")
        prior = line["trace"]
        trace = inspect(text, base, prior)
        hashes = {}
        for arm,spans in views(base,trace).items():
            hashes[arm] = signature(spans)
            if arm in ("ek","genis"):
                require(hashes[arm] == line["hashes"][arm], sid+" P578 "+arm)
            require(codec.decode([i for s in spans for i in s["ids"]]) == text, sid+" "+arm+" geri çözüm")
        slots += n
        accepted += len(prior)
        canonical += sum(len(v["choices"]) for v in prior.values())
        proposed += len(trace)
        lines.append(pack(dict(panel=panel,sentence=sid,trace=trace,hashes=hashes))+"\n")
        if len(lines)%500==0 or len(lines)==2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {canonical} aday · {proposed} öneri")
    require(next(saved,None) is None and (len(lines),slots,accepted,canonical,proposed)
            == (2497,28065,23708,73014,23), "P579 tarama kapsamı")
    atomic(out / "izler.jsonl.gz",gzip.compress("".join(lines).encode("utf8"),mtime=0))
    save(stamp,seal(out,tag))
