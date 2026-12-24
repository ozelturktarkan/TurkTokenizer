"""Freeze a model-blind, attributed news sample. Only regeneration needs pyarrow."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from experiments.p177_document_train.sources import sentence_key
from experiments.p198_input_lm import data
from stable_p21 import ROOT, digest
from training_controls.architecture_p36.overlap import tokens
from training_controls.architecture_p36.reference_index import reference_rows

BASE = Path(__file__).resolve().parent
P198 = data.BASE / "runs/20261205T180209252657Z"
REV = "d3fe5854ca0f59bdcfd9f2bc4da83f4add072afd"
SOURCE = f"https://huggingface.co/datasets/nihalzk/HTV-News/resolve/{REV}/data/validation-00000-of-00001.parquet"
SOURCE_SHA = "6dd7b16b1bd125c743618da00fc0620d3127eaa80cf49b4cf837ac9e86dd9f24"
SIZE = 512
REGISTRY = ROOT / "training_controls/architecture_p36/references.json"


def news_id(url):
    parts = urlsplit(url)
    if parts.hostname in ("halktv.com.tr", "www.halktv.com.tr"):
        match = re.search(r"[-/](\d+)h?/?$", parts.path)
        if match:
            return "halktv:" + match[1]
    return None


def grams(words, n):
    return zip(*(words[i:] for i in range(n)))


def candidate(doc, url, title, body):
    # No tokenizer, model scores, gold annotations, headlines or summaries as inputs.
    sentences = [" ".join(s.split()) for s in re.split(r"(?<=[.!?…])\s+|[\r\n]+", body)]
    indices = sorted(range(len(sentences)), key=lambda i:data.fingerprint(f"P200/sentence/{doc}/{i}"))
    for i in indices:
        s = sentences[i]
        sid = f"{doc}/{i}"
        if not 6 <= len(s.split()) <= 70 or any(v in s for v in ("http", "<", ">")):
            continue
        cut = data.cut(sid, s)
        if not cut or len(tokens(cut[0])) < 4:
            continue
        prefix, target = cut
        article = tokens(body)
        row = dict(id=sid, doc=doc, url=url, title=title, prefix=prefix, target=target,
                   sentence_hash=data.content_key(s), article_hash=data.fingerprint(" ".join(article)))
        return dict(row=row, first4=tuple(tokens(prefix)[:4]), title=tuple(tokens(title)),
                    eights=set(grams(article, 8)), sentences={sentence_key(x) for x in sentences if x})
    return None


def archive_texts(files):
    def note(path):
        files[path.relative_to(ROOT).as_posix()] = digest(path)
    note(REGISTRY)
    for spec in data.read(REGISTRY)["sources"]:
        note(ROOT / spec["path"])
        for _, doc, text in reference_rows(spec):
            yield doc, text, None
    path = ROOT / "results_architecture_p52/raw-corpus.jsonl.gz"
    note(path)
    for r in data.records(path):
        yield r["source_reference"], r["text"], None
    for tree in ("BOUN","IMST"):
        for role in ("train","dev"):
            path = ROOT / f"data/a1a2a3-sources-v1/{tree}/tr_{tree.lower()}-ud-{role}.conllu"
            note(path)
            with path.open(encoding="utf8") as stream:
                for line in stream:
                    if line.startswith("# text = "):
                        yield tree, line[9:].strip(), None
    for role in ("train","dev"):
        path = ROOT / f"experiments/p145_ufakzeka/data/{role}.jsonl"
        note(path)
        with path.open(encoding="utf8") as stream:
            for r in map(json.loads, stream):
                yield r["context_id"], r["text"], None
    path = P198 / "pairs.jsonl.gz"
    note(path)
    for r in data.records(path):
        yield r["doc"], r["prefix"] + r["target"], None
    for filename in ("train.jsonl.gz","document-holdout.jsonl.gz"):
        path = ROOT / "experiments/p177_document_train/material" / filename
        note(path)
        for doc, _, _, full_hash, window, *_ in data.records(path):
            yield doc, " ".join(window), full_hash


def freeze(source):
    import pyarrow.parquet as pq
    if digest(source) != SOURCE_SHA:
        raise ValueError("HTV-News kaynak dosyası sabit sürümle uyuşmuyor")
    table = pq.read_table(source, columns=["Link","Başlık","İçerik"])
    docs = {}
    for r in table.to_pylist():
        url = r["Link"] or ""
        doc = news_id(url.strip())
        if doc and r["Başlık"] and r["İçerik"]:
            docs.setdefault(doc, (url.strip(),r["Başlık"],r["İçerik"]))
    pool = []
    for doc in sorted(docs, key=lambda d:data.fingerprint("P200/document/" + d)):
        c = candidate(doc, *docs[doc])
        if c:
            pool.append(c)
        if len(pool) == 1024:
            break
    # Keep only fingerprints relevant to this frozen candidate pool.
    wanted4 = {c["first4"] for c in pool}
    wanted8 = set().union(*(c["eights"] for c in pool))
    seen4, seen8, seen_sentence, prior_docs = set(), set(), set(), set()
    files = {}
    for doc, text, full_hash in archive_texts(files):
        prior_docs.add(doc)
        words = tokens(text)
        seen4.update(wanted4.intersection(grams(words, 4)))
        seen8.update(wanted8.intersection(grams(words, 8)))
        if full_hash:
            seen_sentence.add(full_hash)
    prior_ids = {news_id(d) for d in prior_docs if d.startswith(("http://","https://"))} | prior_docs
    seen_title, seen_body = set(), set()
    reasons, accepted = Counter(), []
    for c in pool:
        r = c["row"]
        if r["doc"] in prior_ids:
            reason = "prior_document"
        elif c["first4"] in seen4 or c["eights"] & seen8 or c["sentences"] & seen_sentence:
            reason = "content_overlap"
        elif c["title"] in seen_title or r["article_hash"] in seen_body:
            reason = "duplicate_title_or_article"
        else:
            accepted.append(r)
            seen_title.add(c["title"])
            seen_body.add(r["article_hash"])
            seen4.add(c["first4"])
            seen8.update(c["eights"])
            seen_sentence.update(c["sentences"])
            if len(accepted) == SIZE:
                break
            continue
        reasons[reason] += 1
    if len(accepted) != SIZE:
        raise ValueError(f"Yeterli farklı haber yok: {len(accepted)}")
    output = BASE / "fresh.jsonl"
    with output.open("w", encoding="utf8", newline="\n") as stream:
        for r in accepted:
            stream.write(json.dumps(r, ensure_ascii=False) + "\n")
    audit = dict(dataset="nihalzk/HTV-News", url=SOURCE, revision=REV, source_sha256=SOURCE_SHA,
                 source_rows=table.num_rows, candidate_pool=len(pool), skipped=dict(reasons),
                 references=files, selected=len(accepted), sample_sha256=digest(output),
                 docs=len({r["doc"] for r in accepted}), target_bytes=sum(len(r["target"].encode()) for r in accepted))
    (BASE/"material.json").write_text(json.dumps(audit, indent=2)+"\n", encoding="utf8")
    print("Dondurulan haber", len(accepted), "hedef baytı", audit["target_bytes"], "elenen", dict(reasons))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("validation_parquet", type=Path)
    freeze(parser.parse_args().validation_parquet)
