"""Frozen P242 decisions and three document-separated, source-checked TRAIN rows."""
from collections import Counter
from pathlib import Path

from context_p21 import prepare_text, signature
from experiments.p177_document_train.prepare import external_role
from experiments.p177_document_train.sources import sentence_key
from experiments.p198_input_lm.data import read
from experiments.p198_input_lm.run import verified
from experiments.p242_dative_aorist import pilot as previous
from stable_p21 import ROOT, digest

BASE = Path(__file__).resolve().parent
P242 = previous.BASE / "runs/20261212T021428755106Z"
AUDIT = ROOT / "research/p242-gelir-gelmez-dis-train-taniklari.json"
TITLES = {"Yakir Geron", "Billy Elliot", "Alberto Fujimori"}


def verify_inputs():
    manifest = BASE / "preparation.json"
    for name, expected in read(manifest)["inputs"].items():
        if digest(ROOT / name) != expected:
            raise ValueError(f"P243 girdisi değişti {name}")
    verified(P242 / "receipt.json", digest(previous.BASE / "preparation.json"), previous.OUTPUTS)
    return digest(manifest)


def load_material():
    targets = read(P242 / "decisions.json")
    positions = {r["sid"]: r for r in previous.panel()}
    groups = Counter(r["group"] for r in targets)
    if groups != dict(target=4, income=6, manner=6, unlinked=2) or len({r["sid"] for r in targets}) != 18:
        raise ValueError("P242 paneli eksik veya yinelenmiş")
    for row in targets:
        source = positions[row["sid"]]
        if any(row[k] != source[k] for k in ("text", "surface", "document", "group")):
            raise ValueError("Arşiv kararı ve cümle konumu uyuşmuyor " + row["sid"])
        row["start"] = source["start"]
    plan, fit, hold = previous.partitions(targets)
    reserved_docs = fit | hold | set(plan["dev_documents"]) | {r["document"] for r in targets}
    reserved_texts = set(plan["context_by_id"].values()) | {signature(prepare_text(r["text"])) for r in targets}
    rows = [r for r in read(AUDIT)["wiki"] if r["source_newdoc_title"] in TITLES]
    if (len(rows) != 3 or {r["source_newdoc_title"] for r in rows} != TITLES
            or len({r["matched_same_title_raw_train"]["article_id"] for r in rows}) != 3):
        raise ValueError("Üç ayrı makalenin tanığı gerekli")
    for r in rows:
        title, doc = r["source_newdoc_title"], r["source_document"]
        text = r["sentence"]
        sig = signature(prepare_text(text))
        if (doc != "wiki:" + sentence_key(title) or external_role(doc) != 1 or doc in reserved_docs
                or sig in reserved_texts or r["overlap_with_panel_or_p25_context"]):
            raise ValueError(f"TRAIN belge veya içerik ayrımı doğrulanamadı {title}")
        reserved_docs.add(doc)
        reserved_texts.add(sig)
        dat, pos, neg = r["source_triplet"]
        if (r["cue"] not in ("göreve", "iktidara") or dat[2:4] != [r["cue"][:-1], "NOUN"]
                or "Case=Dat" not in dat[4].split("|") or dat[5:] != [pos[0], "obl"]
                or int(dat[0])+1 != int(pos[0]) or int(pos[0])+1 != int(neg[0])
                or not text.startswith(dat[1]+" gelir gelmez", r["left_start"]-len(dat[1])-1)
                or not r["p242_link"] or r["left_candidate_ids"] != previous.VERB_IDS):
            raise ValueError(f"Yönelme bağı veya fiziksel yol doğrulanamadı {title}")
        for token, surface, polarity in ((pos, "gelir", "Pos"), (neg, "gelmez", "Neg")):
            feats = set(token[4].split("|"))
            if (token[1:4] != [surface, "gel", "VERB"]
                    or not {"Tense=Aor", "Number=Sing", "Person=3", "Polarity="+polarity} <= feats):
                raise ValueError(f"Kaynak fiil etiketi uyuşmuyor {title}")
    return rows, targets
