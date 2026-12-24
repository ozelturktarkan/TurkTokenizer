"""Freeze documents before interpreting labels; only the external web section is eligible."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from experiments.p177_document_train.sources import sentence_key
from experiments.p200_fresh_docs.material import archive_texts, grams
from stable_p21 import ROOT, digest
from training_controls.architecture_p36.overlap import tokens

BASE = Path(__file__).resolve().parent
SIZE = 512


def hash_text(value):
    return hashlib.sha256(value.encode("utf8")).hexdigest()


def blocks():
    content = (BASE / "source/web.conllu").read_text(encoding="utf8")
    for block in content.strip().split("\n\n"):
        lines = block.splitlines()
        fields = dict(s[2:].split(" = ", 1) for s in lines if s.startswith("# ") and " = " in s)
        sid = fields["sent_id"]
        doc, suffix = sid.rsplit(":", 1)
        if not suffix.startswith("S") or not suffix[1:].isdigit():
            raise ValueError(sid)
        yield doc, sid, fields["text"], [s.split("\t") for s in lines if not s.startswith("#")]


def history(files):
    yield from archive_texts(files)
    def note(path):
        files[path.relative_to(ROOT).as_posix()] = digest(path)
    news = ROOT / "experiments/p200_fresh_docs/fresh.jsonl"
    note(news)
    for item in map(json.loads, news.read_text(encoding="utf8").splitlines()):
        yield item["doc"], item["prefix"] + item["target"], None
        yield item["doc"], item["title"], None
    def contexts(obj, doc=""):
        if isinstance(obj, list):
            for item in obj:
                yield from contexts(item, doc)
        elif isinstance(obj, dict):
            doc = obj.get("document") or obj.get("doc") or doc
            if isinstance(obj.get("text"), str):
                yield str(doc), obj["text"], None
            for value in obj.values():
                if isinstance(value, (dict, list)):
                    yield from contexts(value, doc)
    for phase in range(206, 225):
        folder, = (ROOT / "experiments").glob(f"p{phase}_*")
        marker = folder / "LATEST_COMPLETE.txt"
        run = Path(marker.read_text(encoding="utf8").strip())
        if run.resolve().parent != (folder / "runs").resolve():
            raise ValueError(str(marker))
        paths = [run / f for f in ("decisions.jsonl", "result.json", "witnesses.json")]
        paths += list(folder.glob("*excerpt*.json"))
        for path in paths:
            if path.is_file():
                note(path)
                with path.open(encoding="utf8") as stream:
                    items = map(json.loads, stream) if path.suffix == ".jsonl" else [json.load(stream)]
                    for item in items:
                        yield from contexts(item)


def freeze_panel():
    all_docs = defaultdict(list)
    by_exact, by_gram = defaultdict(set), defaultdict(set)
    seen_ids = set()
    for doc, sid, text, _ in blocks():
        if sid in seen_ids:
            raise ValueError("Yinelenen kaynak konumu " + sid)
        seen_ids.add(sid)
        words = tokens(text)
        exact = sentence_key(text)
        normal = " ".join(words)
        pieces = set(grams(words, 5))
        all_docs[doc].append((sid, text, normal, pieces))
        by_exact[exact].add(doc)
        by_exact[normal].add(doc)
        for gram in pieces:
            by_gram[gram].add(doc)
    rejected, files = set(), {}
    for doc, text, full_hash in history(files):
        words = tokens(text)
        rejected.update(by_exact.get(" ".join(words), ()))
        if full_hash:
            rejected.update(by_exact.get(full_hash, ()))
        if doc in all_docs:
            rejected.add(doc)
        for gram in grams(words, 5):
            rejected.update(by_gram.get(gram, ()))
    chosen, seen_text, seen_grams = [], set(), set()
    counts = Counter()
    for doc in sorted(all_docs, key=lambda x: hash_text("P225/document/" + x)):
        rows = all_docs[doc]
        if doc in rejected:
            continue
        if any(normal in seen_text or pieces & seen_grams for _, _, normal, pieces in rows):
            counts["duplicate_document_content"] += 1
            continue
        eligible = [r for r in rows if 5 <= len(r[2].split()) <= 80]
        if not eligible:
            counts["length"] += 1
            continue
        sid, text, _, _ = min(eligible, key=lambda r: hash_text("P225/sentence/" + r[0]))
        chosen.append(dict(document=doc, sentence=sid, text=text))
        for _, _, normal, pieces in rows:
            seen_text.add(normal)
            seen_grams.update(pieces)
        if len(chosen) == SIZE:
            break
    if len(chosen) != SIZE:
        raise ValueError(f"Belge sayısı {len(chosen)}/{SIZE}")
    return chosen, dict(source_documents=len(all_docs), source_sentences=len(seen_ids),
                        history_excluded_documents=len(rejected), sampling_skips=dict(counts),
                        selected=len(chosen), history_files=files)
