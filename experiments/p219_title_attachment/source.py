from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p208_context_signals.lexicon import UD, fingerprint, lower
from experiments.p215_reported_actor.sources import joined_span
from morphology_p21 import make_path, source_path


# Coordinates and readings are used to evaluate observations of masked text.
TRMOR = {
    "3.250.6": ("3.250", 441037, "Yılmaz", "person"),
    "3.204.34": ("3.204", 409770, "Doğan", "organization"),
}
IMST_SID = "00131266_331"


def examples(prior_docs, plan):
    rows = []
    previous_texts = set()
    for sent in records(TRAIN):
        doc, sid, tokens = sent["document"], sent["id"], sent["tokens"]
        if doc in prior_docs:
            previous_texts.add(fingerprint(" ".join(t["raw"] for t in tokens)))
        if sid not in TRMOR:
            continue
        expected_doc, line, raw, group = TRMOR[sid]
        index, = [i for i,t in enumerate(tokens) if t["source_line"] == line]
        t = tokens[index]
        if (doc != expected_doc or t["raw"] != raw or t["quality_status"] != "ORIGINAL"
                or t["original_gold"] != t["gold"]):
            raise ValueError("TRMOR TRAIN kaydı değişti " + sid)
        text, start, end = joined_span(tokens, index)
        rows.append(dict(source="TRMOR", document=doc, sentence=sid, start=start, end=end, text=text,
                         word=lower(raw), group=group, reference=source_path(t["gold"])["key"]))
    for path in UD:
        for doc, meta, tokens in blocks(path):
            source = path.parent.name
            doc_id = source + ":" + (doc or "all")
            if doc_id in prior_docs:
                previous_texts.add(fingerprint(meta["text"]))
            if (source, meta["sent_id"]) != ("IMST", IMST_SID):
                continue
            by_id = {t[0]:t for t in tokens}
            title, first, last = (by_id[k] for k in ("3", "4", "5"))
            if (doc_id != "IMST:00131266" or last[1:4] != ["Doğan","Doğan","PROPN"]
                    or "Case=Nom" not in last[5].split("|") or last[6:8] != ["4","flat"]
                    or first[1:4] != ["Mustafa","Mustafa","PROPN"]
                    or title[1] != "Milletvekili" or title[6:8] != ["4","nmod"]):
                raise ValueError("IMST TRAIN unvan ve soyadı referansı uyuşmuyor")
            start, end = aligned(meta["text"], tokens)["5"]
            rows.append(dict(source=source, document=doc_id, sentence=IMST_SID, start=start, end=end,
                             text=meta["text"], word=lower(last[1]), group="person",
                             reference=make_path(last[2], last[3], [], last[3])["key"]))

    held_docs = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    seen_docs = {r["document"] for r in rows}
    marks = {fingerprint(r["text"]) for r in rows}
    if len(rows) != 3 or len(seen_docs) != 3 or seen_docs & (prior_docs | held_docs):
        raise ValueError("Üç ayrı TRAIN belgesi doğrulanamadı")
    if len(marks) != 3 or marks & previous_texts:
        raise ValueError("Hedef cümleler önceki belgelerle örtüşüyor")
    held_contexts = set(plan["context_by_id"].values())
    for row in rows:
        raw = row["text"][row["start"]:row["end"]]
        if (lower(raw) != row["word"] or row["reference"] != make_path(raw,"PROPN",[],"PROPN")["key"]
                or sig(row["text"]) in held_contexts):
            raise ValueError("Hedef aralığı, referans veya belge ayrımı uyuşmuyor " + row["sentence"])
    return rows
