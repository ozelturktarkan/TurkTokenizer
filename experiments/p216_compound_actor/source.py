from collections import defaultdict

from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import blocks
from experiments.p208_context_signals.lexicon import UD, fingerprint
from experiments.p214_given_transfer.transfer import extract
from experiments.p215_reported_actor.sources import joined_span
from morphology_p21 import source_path


def references(tokens, index):
    # TRMOR provides morphological labels. The actor interpretation was reviewed
    # before the run. These paths and positions are used only for evaluation.
    raw = [t["raw"] for t in tokens]
    parts = raw.index("ikram", index+1), raw.index("tadına", index+1)
    i, j = parts
    if (raw[i:i+2] != ["ikram", "ettiği"] or raw[j:j+2] != ["tadına", "baktık"]
            or not index < i < j or raw[index] != "Kanbur'un"):
        raise ValueError("Kayıtlı iki eylemin kaynak konumları uyuşmuyor")
    ref = {}
    for k in (index, i+1, j+1):
        token = tokens[k]
        if token["quality_status"] != "ORIGINAL" or not token["gold"] or token["gold"] != token["original_gold"]:
            raise ValueError("Kök veya eylem referansı özgün TRAIN etiketi taşımıyor")
        ref[k] = source_path(token["gold"])
    # Many TRMOR rows have more than one analysis. Only the original reference
    # is used here, never as input to the surface-based decision.
    def mids(k):
        return [a for a, _ in ref[k]["events"]]
    if (ref[index]["root_pos"] != "PROPN" or mids(index) != ["CASE_GEN"]
            or ref[i+1]["root"] != "et" or mids(i+1) != ["PART_DIK", "POSS_3_SING"]
            or ref[j+1]["root"] != "bak" or mids(j+1) != ["TAM_PAST", "AGR_1_PLUR"]):
        raise ValueError("TRAIN tamlayan, fiilimsi veya kişi etiketi uyuşmuyor")
    return dict(reference=ref[index]["key"], relative_offset=i-index-1, matrix_offset=j-index-1,
                predicate_references=[ref[k]["key"] for k in (i+1, j+1)])


def load_examples(cfg, protected_docs, plan):
    donor, target = cfg["witness"], cfg["target"]
    new_docs = {donor["document"], target["document"]}
    held = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    if len(new_docs) != 2 or new_docs & (protected_docs | held):
        raise ValueError("Yeni TRAIN belgeleri ayrı olmalı")
    outside = set(plan["context_by_id"].values())
    marks = defaultdict(set)
    witness = row = None
    for s in records(TRAIN):
        doc, sid, tokens = s["document"], s["id"], s["tokens"]
        if doc not in protected_docs and doc not in new_docs:
            continue
        text = " ".join(t["raw"] for t in tokens)
        mark = fingerprint(text)
        if mark:
            marks[doc].add(mark)
        if (doc, sid) == (donor["document"], donor["sentence"]):
            hit = extract(tokens, donor["first_line"])
            if (witness or not hit or (hit["first"], hit["surname"], hit["role"]) != ("mehmet", "can", "mühendis")
                    or sig(text) in outside):
                raise ValueError("Mehmet Can tanığı doğrulanamadı")
            witness = dict(**hit, document=doc, sentence=sid)
        if (doc, sid) == (target["document"], target["sentence"]):
            index = next(i for i,t in enumerate(tokens) if t["source_line"] == target["target_line"])
            text, start, end = joined_span(tokens, index)
            if row or sig(text) in outside:
                raise ValueError("Hedef cümle tek ve ayrı olmalı")
            row = dict(document=doc, sentence=sid, text=text, start=start, end=end, **references(tokens, index))
    for doc, meta, _ in blocks(UD[0]):
        name = "IMST:" + str(doc)
        if name in protected_docs:
            mark = fingerprint(meta["text"])
            if mark:
                marks[name].add(mark)
    if witness is None or row is None or set(marks) != protected_docs | new_docs:
        raise ValueError("Kaynak kayıtlarının veya korunan belgelerin bir bölümü eksik")
    prior = set().union(*(marks[d] for d in protected_docs))
    overlap = {d + "/önceki": len(prior & marks[d]) for d in sorted(new_docs)}
    overlap["tanık/hedef"] = len(marks[donor["document"]] & marks[target["document"]])
    if any(overlap.values()):
        raise ValueError("Tanık veya hedef normalize cümle paylaşıyor " + str(overlap))
    return witness, row, overlap
