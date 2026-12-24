from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p208_context_signals.lexicon import UD, fingerprint, unmark
from experiments.p215_reported_actor.sources import joined_span
from morphology_p21 import make_path, source_path


# Source coordinates and evaluation criteria. The selector only sees the
# masked spelling, neighbouring text and candidate inventory.
TRMOR = {
    "3.16.34": (228119, "Yılmaz", "positive"),
    "3.357.33": (523336, "yılmaz", "negative"),
    "3.24.62": (234489, "doğan", "negative"),
    "3.171.3": (378921, "Hakan", "reference"),
}
UD_CASES = {
    ("IMST", "00111211_172"): ("5", "Doğan", "positive"),
    ("BOUN", "news_1414"): ("4", "Hakan", "reference"),
}
EXPECTED_IDS = {"yılmaz": 330448, "doğan": 337826}


def examples(plan):
    rows = []
    held = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    outside = set(plan["context_by_id"].values())

    def add(source, document, sentence, text, start, end, raw, group, key, label):
        if document in held or sig(text) in outside or text[start:end] != raw:
            raise ValueError("TRAIN ayrımı veya özgün hedef aralığı bozuldu " + sentence)
        rows.append(dict(source=source, document=document, sentence=sentence, text=text, start=start,
                         end=end, word=unmark(raw), group=group, reference=key, source_label=label))

    for sent in records(TRAIN):
        sid = sent["id"]
        if sid not in TRMOR:
            continue
        line, raw, group = TRMOR[sid]
        index, = [i for i,t in enumerate(sent["tokens"]) if t["source_line"] == line]
        t = sent["tokens"][index]
        if t["raw"] != raw or t["quality_status"] != "ORIGINAL" or t["gold"] != t["original_gold"]:
            raise ValueError("Özgün TRMOR kaydı uyuşmuyor " + sid)
        text, start, end = joined_span(sent["tokens"], index)
        add("TRMOR", sent["document"], sid, text, start, end, raw, group, source_path(t["gold"])["key"], t["gold"])

    for path in UD:
        source = path.parent.name
        for doc, meta, tokens in blocks(path):
            sid = meta["sent_id"]
            if (source, sid) not in UD_CASES:
                continue
            token, raw, group = UD_CASES[source, sid]
            t, = [t for t in tokens if t[0] == token]
            if t[1:4] != [raw, raw, "PROPN"] or "Case=Nom" not in t[5].split("|"):
                raise ValueError("Özgün UD hedefi uyuşmuyor " + sid)
            start, end = aligned(meta["text"], tokens)[token]
            key = make_path(t[2], t[3], [], t[3])["key"]
            add(source, source + ":" + (doc or "all"), sid, meta["text"], start, end, raw,
                group, key, t[3] + " " + t[5])

    if len(rows) != 6 or len({fingerprint(r["text"]) for r in rows}) != 6:
        raise ValueError("Altı ayrı TRAIN cümlesi bekleniyor")
    return rows
