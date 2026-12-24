"""Aynı P577 kopyasında bütün kabul yollarını karşılaştır. Etiketleri okuma."""
from collections import defaultdict
import gzip
from context_p21 import MORPH_KINDS, prepare_text
from candidates_p21 import encodable, encode_path
from experiments.p563_uc_sistem_dev_web.hazirla import pack, sha
from experiments.p576_yirmi_alternatif.izler import Physical, context, closed, project, signature
from experiments.p577_ek_karar_ve_ikileme import izler as prior
from .hazirla import C, RUN, FREQ, read, stream, save, atomic, require, digest
from .kural import Word, ARMS, compare


def batches(data):
    saved = stream(RUN / "izler.jsonl.gz")
    for panel, doc, paths, _, _, n in prior.batches(data):
        line = next(saved)
        sid = doc["sentence"]
        require((line["panel"], line["sentence"]) == (panel, sid), sid + " P577 sırası")
        base = prior.views(paths, line["trace"])["ek"]
        require(signature(base) == line["hashes"]["ek"], sid + " P577 ana kopya")
        yield panel, doc, base, n
    require(next(saved, None) is None, "Fazla P577 kaydı")


def enumerate_paths(raw, span, physical, cache):
    # P571'in aday anahtarları ile P21'in aynı yüzeydeki bütün fiziksel yollarını eşle.
    stamp = (raw, span["physical_order"])
    if stamp not in cache:
        native = physical.engine.candidates(raw)
        paths = native["paths"]
        require(native["search_complete"] and paths and
                sha([(p["key"], p["parts"]) for p in paths]) == span["physical_order"],
                raw + " P21 aday sırası")
        grouped = defaultdict(set)
        count = defaultdict(int)
        missing = defaultdict(int)
        for item in paths:
            k = item["key"]
            count[k] += 1
            if not encodable(item, physical.codec):
                missing[k] += 1
                continue
            ids = tuple(map(int, encode_path(item, physical.codec, raw)))
            require(ids and all(0 <= i < 345127 for i in ids) and physical.codec.decode(list(ids)) == raw,
                    raw + " fiziksel aday")
            grouped[k].add(ids)
        cache[stamp] = [dict(key=k, paths=[list(x) for x in sorted(grouped[k])],
                             native=count[k], unencodable=missing[k]) for k in sorted(count)]
    candidates = cache[stamp]
    require([v["key"] for v in candidates] == span["keys"] and
            any(v["key"] == span["chosen"] and span["ids"] in v["paths"] for v in candidates),
            raw + " P577 seçim ve aday kimlikleri")
    return candidates


def sentence(text, base, physical, cache, words):
    units = prepare_text(text).units
    tokens = []
    for u, s in zip(units, base, strict=True):
        require((u.start,u.end,u.kind) == (s["start"],s["end"],s["kind"]), "P577 aralığı")
        raw = text[u.start:u.end]
        if s["route"] == "MORPH":
            require(u.kind in MORPH_KINDS and s["complete"] and s["boundary"] and s["chosen"] in s["keys"]
                    and s["chosen_ids"] == s["ids"], raw + " P577 kabulü")
            tokens.append(Word(raw, s["chosen"], tuple(s["keys"])))
        else:
            tokens.append(Word(raw))
    trace = {}
    for i, (s, t) in enumerate(zip(base, tokens, strict=True)):
        if not t.key:
            continue
        candidates = enumerate_paths(t.raw, s, physical, cache)
        left, right = ([tokens[j] for j in context(units, tokens, i, step)] for step in (-1, 1))
        # P574–P577 tarafından önceden değiştirilmiş yollar kaynak durumuna bakılmadan korunur.
        hold = s["reason"] == "P574_SHADOW"
        d = compare(t, candidates, left, right, words.get(t.raw, {}), protected=hold)
        trace[str(i)] = dict(start=s["start"], end=s["end"], key=t.key, base_ids=s["ids"],
                             protected=hold, **d)
    return trace


def views(base, trace):
    return {"ek": base, **{k: project(base, trace, k) for k in ARMS}}


def seal(out, tag):
    return dict(phase="P578", preparation=tag, source=digest(RUN / "izler.jsonl.gz"),
                hash=digest(out / "izler.jsonl.gz"), sentences=2497, slots=28065)


def scan(out, tag, data, tick):
    closed(C, read(C / "receipt.json")["preparation"], data)
    stamp = out / "iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp) == seal(out, tag), "P578 kapalı izler")
        tick("Kayıtlı kararlar doğrulandı. Ölçümden devam")
        return
    freq = read(FREQ)
    require(freq["scope"] == "P20_BOUNDARY_ELIGIBLE_KNOWN_NATURAL_FULL" and not freq["authored_counts"],
            "P21 doğal sıklıkları")
    physical = Physical()
    cache = {}
    slots = admitted = total = 0
    parts = out / "partiler"
    parts.mkdir(exist_ok=True)
    files = []
    chunk = []
    for n, (panel, doc, base, count) in enumerate(batches(data), 1):
        chunk.append((panel, doc, base))
        slots += count
        if len(chunk) < 100 and n != 2497:
            continue
        f, m = parts / f"{n}.jsonl.gz", parts / f"{n}.json"
        expected = dict(preparation=tag, end=n, inputs=sha([(p,d["sentence"],d["text"],signature(b))
                                                            for p,d,b in chunk]))
        if m.exists():
            meta = read(m)
            require(meta["batch"] == expected and meta["hash"] == digest(f), f.name + " makbuz")
        else:
            lines = []
            amount = keys = 0
            for label, record, spans in chunk:
                text = record["text"]
                trace = sentence(text, spans, physical, cache, freq["words"])
                amount += len(trace)
                keys += sum(len(v["choices"]) for v in trace.values())
                hashes = {}
                for arm, items in views(spans, trace).items():
                    require(physical.codec.decode([i for s in items for i in s["ids"]]) == text,
                            record["sentence"] + " " + arm + " geri çözüm")
                    hashes[arm] = signature(items)
                lines.append(pack(dict(panel=label, sentence=record["sentence"], trace=trace, hashes=hashes))+"\n")
            atomic(f, gzip.compress("".join(lines).encode("utf8"), compresslevel=3, mtime=0))
            meta = dict(batch=expected, hash=digest(f), admitted=amount, keys=keys)
            save(m, meta)
        files.append(f)
        chunk.clear()
        admitted += meta["admitted"]
        total += meta["keys"]
        tick(f"{panel} · {n}/2497 cümle · {admitted} kabul birimi · {total} kanonik aday")
    require(slots == 28065 and len(files) == 25 and not chunk and total >= admitted > 0, "P578 iz kapsamı")
    # gzip okuyucusu ardışık üyeleri tek akış olarak okur.
    atomic(out / "izler.jsonl.gz", b"".join(f.read_bytes() for f in files))
    save(stamp, seal(out, tag))
