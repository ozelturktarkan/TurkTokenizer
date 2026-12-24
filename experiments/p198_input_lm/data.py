"""Paired, lossless prefix encodings. The tokenizer never receives the continuation."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
import re
import unicodedata

from stable_p21 import ROOT

BASE = ROOT / "experiments/p198_input_lm"
P185 = ROOT / "experiments/p185_plural_owner/runs/20261201T144819024492Z"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
DEV = ROOT / "results_architecture_p21/dev-aligned-source.jsonl.gz"
TRAIN_PLAN = ROOT / "results_architecture_p21/document-plan.json"
DEV_PLAN = ROOT / "results_architecture_p25/document-plan.json"
CAP = {"train": 3072, "dev": 512}
PREFIX_BYTES, TARGET_BYTES = 80, 16
VOCAB = 345127
ARMS = ("P185", "BPE")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def records(path):
    with gzip.open(path, "rt", encoding="utf8") as stream:
        yield from map(json.loads, stream)


def fingerprint(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


def content_key(text):
    return fingerprint("".join(unicodedata.normalize("NFKC", text).casefold().split()))


def cut(sid, text):
    # Choose a boundary solely by ID and word positions, before either tokenizer runs.
    starts = [m.start() for m in re.finditer(r"\S+", text)]
    candidates = [i for i in starts[4:13] if len(text[:i].encode()) <= PREFIX_BYTES]
    if not candidates:
        return None
    stop = candidates[int(fingerprint("cut:" + sid)[:12], 16) % len(candidates)]
    target = text[stop:].encode()[:TARGET_BYTES]
    # Keep the last UTF-8 character whole in the persisted human-readable sample.
    target = target.decode("utf8", errors="ignore")
    if not target.strip():
        return None
    return text[:stop], target


def sources():
    train_docs = set(read(TRAIN_PLAN)["documents"])
    plan = read(DEV_PLAN)
    dev_docs = set(plan["dev_documents"])
    calib = set(plan["fit_documents"] + plan["threshold_documents"])
    if train_docs & dev_docs or (train_docs | dev_docs) & calib:
        raise ValueError("TRAIN, DEV ve CALIB belge listeleri örtüşüyor")
    data = {"train": {}, "dev": {}}
    for split, path, docs in (("train", TRAIN, train_docs), ("dev", DEV, dev_docs)):
        for row in records(path):
            sid, doc = row["id"], row["document"]
            if doc not in docs:
                raise ValueError(f"Belge bölümü farklı {split} {doc}")
            # The original source_view convention joins corpus tokens with one space.
            text = " ".join(t["raw"] for t in row["tokens"]) if split == "train" else row["text"]
            previous = data[split].setdefault(sid, (doc, text))
            if previous != (doc, text):
                raise ValueError(f"Aynı cümle kimliğinde farklı metin {sid}")
    return data


def choose(data, caps=CAP):
    pools, signatures = {}, {}
    for split, entries in data.items():
        rows = []
        full, prefixes = set(), set()
        for sid, (doc, text) in entries.items():
            whole = content_key(text)
            full.add(whole)
            parts = cut(sid, text)
            if parts:
                prefix, target = parts
                key = content_key(prefix)
                prefixes.add(key)
                rows.append((sid, doc, prefix, target, whole, key))
        pools[split], signatures[split] = rows, (full, prefixes)
    overlap = [a & b for a, b in zip(signatures["train"], signatures["dev"], strict=True)]
    result = {}
    for split, rows in pools.items():
        groups = defaultdict(list)
        seen_sentences, seen_prefixes = set(), set()
        for sid, doc, prefix, target, whole, key in sorted(rows, key=lambda r: fingerprint("pick:" + r[0])):
            if whole in overlap[0] or key in overlap[1] or whole in seen_sentences or key in seen_prefixes:
                continue
            seen_sentences.add(whole)
            seen_prefixes.add(key)
            groups[doc].append(dict(id=sid, doc=doc, prefix=prefix, target=target, sentence_hash=whole))
        selected = []
        docs = sorted(groups, key=lambda d: fingerprint("doc:" + d))
        for depth in range(max(map(len, groups.values()), default=0)):
            selected.extend(groups[d][depth] for d in docs if len(groups[d]) > depth)
            if len(selected) >= caps[split]:
                break
        result[split] = selected[:caps[split]]
    if {r["doc"] for r in result["train"]} & {r["doc"] for r in result["dev"]}:
        raise ValueError("Seçilen belgeler örtüşüyor")
    return result, dict(shared_sentences_excluded=len(overlap[0]), shared_prefixes_excluded=len(overlap[1]))


def encode_pair(tokenizer, prefix):
    raw = prefix.encode()
    ids = {"P185": tokenizer.encode(prefix), "BPE": tokenizer.codec.encode_bytes(raw)}
    lo, hi = tokenizer.codec.ranges["bpe"]
    if not all(lo <= i < hi for i in ids["BPE"]):
        raise ValueError("Düz BPE kolunda BPE dışı ID")
    for arm, seq in ids.items():
        if (not 0 < len(seq) <= len(raw) or any(not 8 <= i < VOCAB for i in seq)
                or tokenizer.codec.decode_bytes(seq) != raw):
            raise ValueError("Girdi geri çözümünde hata " + arm)
    return ids


def prepare(out, tick):
    from experiments.p185_plural_owner import model
    tick("Belge ve içerik ayrımı")
    splits, audit = choose(sources())
    for split, rows in splits.items():
        if len(rows) != CAP[split]:
            raise ValueError(f"{split} için {len(rows)} uygun örnek var, beklenen {CAP[split]}")
    if len({r["doc"] for r in splits["dev"]}) < 2:
        raise ValueError("Belge belirsizliği için yetersiz DEV belgesi")
    tick("Donmuş P185 ve aynı codec ile düz BPE")
    tok = model.tokenizer()
    reference = read(P185 / "result.json")
    identity = dict(a1=tok.a1_contract_id, a3=tok.scorer.model_id, gate=tok.gate.model_id)
    if any(reference[k] != v for k, v in identity.items()) or len(tok.codec.entries) != VOCAB:
        raise ValueError("P185 kimlikleri veya fiziksel sözlük farklı")
    stats = {}
    with gzip.open(out / "pairs.jsonl.gz", "wt", encoding="utf8") as stream:
        for split, rows in splits.items():
            counts = Counter(documents=len({r["doc"] for r in rows}), samples=len(rows))
            for n, row in enumerate(rows, 1):
                pair = encode_pair(tok, row["prefix"])
                counts.update(prefix_bytes=len(row["prefix"].encode()), target_bytes=len(row["target"].encode()),
                              different_sequences=int(pair["P185"] != pair["BPE"]))
                counts.update({arm + "_ids": len(pair[arm]) for arm in ARMS})
                stream.write(json.dumps(dict(row, split=split, **pair), ensure_ascii=False) + "\n")
                if n % 128 == 0:
                    tick(f"{split} girdi çifti {n}/{len(rows)}")
            if not counts["different_sequences"]:
                raise ValueError("İki kol aynı ID dizilerini üretti")
            stats[split] = dict(counts)
    return dict(identity=identity, split=stats, **audit)
