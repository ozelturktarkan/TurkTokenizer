"""RC2 yalnız görünen bağlamı alır. Soru, seçenek ve devam verisi dışarıda kalır."""
from collections import Counter
from contextlib import contextmanager
import json
import re

from experiments.p607_bagimsiz_rust_rc2.istemci import client, once
from experiments.p607_bagimsiz_rust_rc2.paket import installed
from ortak import P129, P607, atomic, digest, marker, read, require, rows, save


@contextmanager
def rust(out):
    with installed(P607, read(P607/"paket.json")) as package:
        v = once(package, "--verify")
        require(v["version"]=="v0.2.0-rc.2" and v["engine"]=="P601-Rust" and
                v["vocabulary_size"]==345127 and v["verified_files"]==27, "P607 sürümü")
        with client(package, out) as ask:
            yield ask


def word_features(span, schema):
    if span["route"] == "BPE":
        return [], 0
    require(span["route"]=="MORPH" and span["chosen"] and span["chosen_ids"]==span["ids"], "RC2 sözcük yolu")
    _, root_pos, events, final_pos = json.loads(span["chosen"])
    names = {"ROOTPOS:"+root_pos, "FINALPOS:"+final_pos}
    names.update("MORPH:"+tag for tag,_ in events)
    return sorted(schema[k] for k in names if k in schema), len(names-schema.keys())


def annotate(ask, text, schema):
    detail = ask("analyze",text=text,audit=True)
    ids = detail["input_ids"]
    require(detail["raw"]==text and detail["engine"]=="P601-Rust" and
            detail["tokenizer_version"]=="v0.2.0-rc.2" and
            ids==[i for s in detail["spans"] for i in s["ids"]] and
            ask("decode", ids=ids)["text"]==text, "Bağlam geri çözümü")
    spans = [s for s in detail["spans"] if s["kind"]=="WORD"]
    bounds = [m.span() for m in re.finditer(r"\w+",text)]
    require(bounds and bounds==[(s["start"],s["end"]) for s in spans], "P129 sözcük sınırları · "+text)
    return [(*word_features(s,schema), s["route"]) for s in spans]


def prepare_qa(out, tick):
    folder = out/"data"
    folder.mkdir(exist_ok=True)
    files = [folder/name for name in ("train.jsonl","eval.jsonl","schema.json","manifest.json")] + [out/"protocol.json"]
    if marker(out,"qa-data",files):
        tick("P129 · kayıtlı RC2 özellikleri doğrulandı")
        return
    schema = read(P129/"data/schema.json")["features"]
    episodes = read(P129/"data/episodes.json")
    require(len(episodes)==len({e["id"] for e in episodes})==len({e["group"] for e in episodes})==4000,
            "P129 bağlam ayrımı")
    features = {}
    cache = {}
    counts = {k:Counter() for k in ("train","eval")}
    with rust(out) as ask:
        for index, ep in enumerate(episodes,1):
            key = "train" if ep["split"]=="train" else "eval"
            # P128 ilişki dizisi ve Qwen sözcük sırası sabit. Yalnız cümle metnini çözümle.
            words = []
            for event in ep["events"]:
                text = event["text"]
                if text not in cache:
                    cache[text] = annotate(ask,text,schema)
                for word, unknown, route in cache[text]:
                    words.append(word)
                    counts[key][route] += 1
                    counts[key]["schema_unknown"] += unknown
            features[ep["id"]] = ep["context"], ep["group"], words
            if index%250==0:
                tick(f"RC2 · P129 bağlamı {index}/4000 · {len(cache)} farklı cümle")
    for split, n in (("train",7200),("eval",4800)):
        data = rows(P129/f"data/{split}.jsonl")
        require(len(data)==len({r["id"] for r in data})==n,"Soru sayısı · "+split)
        seen = set()
        for r in data:
            key = r["id"].rsplit(":",1)[0]
            context, group, words = features[key]
            require(group==r["group"] and r["prompt"].startswith(context+"\nSoru: ") and
                    (r["split"]=="train")==(split=="train") and
                    len(r["ids"])==len(r["word_ids"]) and
                    {i for i in r["word_ids"] if i>=0}==set(range(len(words))) and
                    len(r["features"])==len(words)<=16 and
                    all(len(w)<=48 for w in words) and
                    all(0<=a<len(words) and 0<=b<len(words) and 1<=t<=6 for a,b,t in r["edges"]),
                    "Bağlam ve Qwen hizası · "+r["id"])
            if key not in seen:
                counts[split]["changed_words"] += sum(u!=v for u,v in zip(r["features"],words,strict=True))
                seen.add(key)
            counts[split]["edge_questions"] += int(bool(r["edges"]))
            r["features"] = words
        require(len(seen)*3==n, "Soru grupları")
        dest = folder/(split+".jsonl")
        atomic(dest, "".join(json.dumps(r,ensure_ascii=False)+"\n" for r in data))
        for old,new in zip(rows(P129/f"data/{split}.jsonl"),rows(dest),strict=True):
            old.pop("features")
            new.pop("features")
            require(old==new,"Soru veya ilişki değişti")
    require(counts["train"]["MORPH"] and counts["train"]["changed_words"], "TRAIN üzerinde yeni işaret yok")
    save(folder/"schema.json",dict(features=schema, source="P129 TRAIN vocabulary, RC2 accepted analysis only"))
    meta = read(P129/"data/manifest.json")
    save(folder/"manifest.json",dict(label_token_ids=meta["label_token_ids"], rows=meta["rows"],
         source=digest(P129/"data/manifest.json"), counts=counts, unique_sentences=len(cache),
         files_sha256={p.name:digest(p) for p in files[:3]}))
    protocol=read(P129/"protocol.json")
    protocol.update(stage="P609", source_protocol=digest(P129/"protocol.json"),
                    arms=["graph"], archived_controls=["plain","morph","shuffled","graph"],
                    treatment="RC2 selected features, unchanged Qwen IDs and P129 G0 edges",
                    plan=digest(out/"plan.json"))
    protocol["controls"]["features"]="RC2 accepted path only, P129 frozen TRAIN vocabulary"
    save(out/"protocol.json",protocol)
    marker(out,"qa-data",files,True)
