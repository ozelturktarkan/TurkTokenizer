"""Aynı bağlamdaki önerileri yeniden doğrula, iki ayrı kopyanın karar izlerini kapat."""
import gzip
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p576_yirmi_alternatif import izler as source
from experiments.p576_yirmi_alternatif.izler import Physical, project, signature
from .hazirla import C, RUN, read, save, atomic, stream, require, digest
from .kural import ARMS, separate


def batches(data):
    saved = stream(RUN / "izler.jsonl.gz")
    for panel, doc, common, prior, count in source.batches(data):
        line = next(saved)
        sid = doc["sentence"]
        require((panel, sid) == (line["panel"], line["sentence"]), sid + " P576 sıra")
        paths = source.views(common, line["trace"])
        require({k: signature(v) for k, v in paths.items()} == line["hashes"], sid + " P576 dizileri")
        yield panel, doc, paths, prior, line["trace"], count
    require(next(saved, None) is None, "P576 fazla kayıt")


def partition(text, base, proposals):
    trace = {}
    for j, v in proposals.items():
        s = base[int(j)]
        raw = text[s["start"]:s["end"]]
        use, policy = separate(raw, v["key"], v["alt"], v["left"], v["right"],
                               v["arms"], v["same_ids"])
        if "yapisal" in v["arms"]:
            require(not use and s["chosen"] == v["alt"] and s["ids"] == v["ids"], j + " taban")
            continue
        require(s["chosen"] == v["key"] and s["ids"] == s["chosen_ids"]
                and s["route"] == "MORPH" and v["alt"] in s["keys"]
                and len(use) <= 1 and bool(use) == ("genis" in v["arms"]), j + " ayrım")
        trace[j] = dict(v, source_arms=v["arms"], arms=list(use), policy=policy)
    return trace


def views(paths, trace):
    base = paths["yapisal"]
    return {"yapisal": base, "genis": paths["genis"],
            **{arm: project(base, trace, arm) for arm in ARMS}}


def seal(out, tag):
    return dict(phase="P577", preparation=tag, source=digest(RUN / "izler.jsonl.gz"),
                hash=digest(out / "izler.jsonl.gz"), sentences=2497, slots=28065,
                prior_pairs=411, pending_pairs=405)


def scan(out, tag, data, tick):
    source.closed(C, read(C / "receipt.json")["preparation"], data)
    stamp = out / "iz_makbuzu.json"
    if stamp.is_file():
        require(read(stamp) == seal(out, tag), "P577 kayıtlı kararlar")
        tick("Kayıtlı izler doğrulandı. Ölçümden devam ediliyor")
        return
    physical = Physical()
    lines = []
    slots = prior_pairs = pending = same = 0
    for panel, doc, paths, prior, saved, count in batches(data):
        sid, text = doc["sentence"], doc["text"]
        # Aynı cümledeki başka bir seçimi ipucuna dönüştürmeden P576 kanıtlarını doğrula.
        proposals = source.proposal_trace(text, paths["baglam"], prior, physical)
        require(proposals == saved, sid + " P576 adaylar ve bağlam")
        trace = partition(text, paths["yapisal"], proposals)
        slots += count
        prior_pairs += len(proposals)
        pending += len(trace)
        same += sum(v["same_ids"] for v in trace.values())
        hashes = {}
        for arm, spans in views(paths, trace).items():
            require(physical.codec.decode([i for s in spans for i in s["ids"]]) == text,
                    sid + " " + arm + " geri çözüm")
            hashes[arm] = signature(spans)
        lines.append(pack(dict(panel=panel, sentence=sid, trace=trace, hashes=hashes)) + "\n")
        if len(lines) % 500 == 0 or len(lines) == 2497:
            tick(f"{panel} · {len(lines)}/2497 cümle · {slots} konum · {pending} aday çifti")
    require((len(lines), slots, prior_pairs, pending, same) == (2497, 28065, 411, 405, 89),
            "P577 aday kapsamı")
    atomic(out / "izler.jsonl.gz", gzip.compress("".join(lines).encode("utf8"), mtime=0))
    save(stamp, seal(out, tag))
