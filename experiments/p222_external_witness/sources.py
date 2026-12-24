"""Read the twelve preselected nominative surname occurrences from their TRAIN sources."""
import json
import lzma
import re
import unicodedata
from collections import Counter
from pathlib import Path

from experiments.p177_document_train.sources import MAT, sentence_key
from experiments.p180_bulk_admission.run import sig
from experiments.p198_input_lm.data import ROOT, TRAIN, DEV_PLAN, read, records
from experiments.p208_context_signals.lexicon import fingerprint

BASE = Path(__file__).resolve().parent
P221 = ROOT / "experiments/p221_surname_reference"
PANEL = P221 / "runs/20261209T145714039798Z"
IMST = ROOT / "data/a1a2a3-sources-v1/IMST/tr_imst-ud-train.conllu"

# Anchors are original file line numbers, starting at one (after decompression for wiki).
# For a surname occurring twice in a sentence the first occurrence is the selected one.
PARLA = [
    ("Serdaroğlu", "2020-12-09-tbmm-T27", 6126, "Rıfat Serdaroğlu"),
    ("Çakmakoğlu", "2011-12-09-tbmm-T24", 27198, "Sabahattin Çakmakoğlu"),
    ("Canalioğlu", "2011-10-04-tbmm-T24", 9084, "Mehmet Volkan Canalioğlu"),
    ("Kadıoğlu", "2013-03-06-tbmm-T24", 18541, "Belediye Başkanı Necmi Kadıoğlu"),
    ("Çavuşoğlu", "2019-11-06-tbmm-T27", 77004, "Mevlüt Çavuşoğlu"),
    ("Eroğlu", "2011-10-11-tbmm-T24", 593, "Veysel Eroğlu"),
]

def locations():
    for name, session, line, cue in PARLA:
        stem = "ParlaMint-TR_" + session
        yield name, MAT / "conllu" / (stem + ".conllu"), line, "parla:" + stem, cue
    for name, line, doc, cue in [
        ("Tahincioğlu", 40542, "20200000", "diyen Tahincioğlu"),
        ("Karaosmanoğlu", 28576, "00131266", "Karaosmanoğlu Başbakan Yardımcısı"),
        ("Babaoğlu", 19811, "00095233", "psikiyatrist Ali Babaoğlu"),
    ]:
        yield name, IMST, line, "imst:" + doc, cue
    for name, shard, line, title, cue in [
        ("Behramoğlu", "000", 641911, "13 Nisan", "Ataol Behramoğlu, Türk şair ve yazar"),
        ("Tabanlıoğlu", "003", 10245562, "Enver Tokay", "Hayati Tabanlıoğlu, Ayhan Tayman"),
        ("Orakçıoğlu", "004", 839697, "Damat Tween", "Süleyman Orakçıoğlu ve Halidun Orakçıoğlu tarafından"),
    ]:
        yield name, MAT / ("tr-wikipedia-" + shard + ".conllu.xz"), line, "wiki:" + sentence_key(title), cue


def extract(name, path, anchor, doc, cue):
    opener = lzma.open if path.suffix == ".xz" else open
    header = b""
    block = []
    with opener(path, "rb") as stream:
        for number, line in enumerate(stream, 1):
            if line.startswith(b"# newdoc"):
                header = line
            if not line.strip():
                if number > anchor:
                    break
                block.clear()
            else:
                block.append((number, line))
    meta = {}
    tokens = []
    for number, line in block:
        value = line.decode("utf8").strip()
        if value.startswith("# ") and " = " in value:
            key, item = value[2:].split(" = ", 1)
            meta[key] = item
        elif value.split("\t")[0].isdigit():
            tokens.append((number, value.split("\t")))
    if doc.startswith("wiki:"):
        title = header.decode().partition("=")[2].strip().replace("_", " ")
        actual = "wiki:" + sentence_key(unicodedata.normalize("NFC", title))
    elif path == IMST:
        actual = "imst:" + header.decode().partition("=")[2].strip()
    else:
        actual = "parla:" + path.stem
    text = meta["text"]
    token_line, cols = next((n, cs) for n, cs in tokens if cs[1] == name)
    anchors = {n for n, line in block if line.startswith(b"# text = ")} | {token_line}
    if (actual != doc or anchor not in anchors or cue not in text or cols[2:4] != [name, "PROPN"]
            or "Case=Nom" not in cols[5].split("|") or "Number=Sing" not in cols[5].split("|")
            or "psor" in cols[5]):
        raise ValueError(f"Tanık kaynağı veya yalın yol farklı: {name}, {path.name}:{anchor}")
    start = re.search(r"(?<!\w)" + re.escape(name) + r"(?![\w'’])", text).start()
    return dict(raw=name, document=doc, sentence=meta.get("sent_id", f"{path.name}/{anchor}"),
                source=path.relative_to(ROOT).as_posix(), line=token_line, cue=cue, text=text,
                start=start, end=start+len(name), lemma=cols[2], pos=cols[3], features=cols[5])


def panel():
    with (PANEL / "decisions.jsonl").open(encoding="utf8") as f:
        rows = [json.loads(line) for line in f]
    targets = [r for r in rows if r["group"] == "target" and r["person"]
               and r["moved_counts"]["other_doc_corrected"] == 0]
    names = Counter(r["raw"] for r in targets)
    if (len(rows) != 160 or len(targets) != 14 or len(names) != 12
            or names.keys() != {item[0] for item in locations()}
            or sum(r["group"] == "place_org" for r in rows) != 33):
        raise ValueError("P221 paneli veya 14 hedef farklı")
    return rows, {r["line"] for r in targets}


def donors(rows):
    selected = [extract(*location) for location in locations()]
    train_docs = {r[0] for r in records(MAT / "train.jsonl.gz")}
    held_text = set(read(DEV_PLAN)["context_by_id"].values())
    # Using a new observation also requires that its sentence wasn't already in TRMOR TRAIN.
    forbidden = {fingerprint(" ".join(t["raw"] for t in s["tokens"])) for s in records(TRAIN)}
    forbidden.update(fingerprint(r["text"]) for r in rows)
    seen = set()
    for w in selected:
        mark = fingerprint(w["text"])
        if (not w["document"].startswith("imst:") and w["document"] not in train_docs
                or mark in forbidden or mark in seen or sig(w["text"]) in held_text):
            raise ValueError("Belge bölümü veya cümle örtüşmesi: " + w["raw"])
        seen.add(mark)
    return selected
