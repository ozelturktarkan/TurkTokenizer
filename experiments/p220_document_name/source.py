"""Read the three known TRAIN documents in source order. Labels are evaluation-only."""
from collections import defaultdict

from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p208_context_signals.lexicon import UD
from experiments.p208_context_signals.signals import TOKEN
from experiments.p215_reported_actor.sources import joined_span
from morphology_p21 import make_path, source_path


IMST = "IMST:00131266"
DOCS = {IMST, "3.277", "3.111"}
# Coordinate, literal surface and audit role, never available to the name rule.
TR = {
    "3.277.1": (458619, "Çelik", "faruk_anchor"),
    "3.277.9": (458798, "Çelik'le", "osman_ins"),
    "3.277.52": (459548, "Çelik", "osman_nom_1"),
    "3.277.53": (459570, "Çelik", "osman_nom_2"),
    "3.111.71": (314137, "Mumcu'ya", "ugur_earlier"),
    "3.111.73": (314162, "Mumcu", "foundation"),
}
IMST_ROLES = {"00131266_331": "mustafa_anchor", "00131266_333": "mustafa_repeat"}


def load_documents(plan):
    documents = defaultdict(list)
    roles = set()
    held = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    held_texts = set(plan["context_by_id"].values())
    if held & DOCS:
        raise ValueError("P220 belge ayrımı uyuşmuyor")

    def add(doc, sid, text, target=None):
        spans = list(TOKEN.finditer(text))
        sentence = dict(sentence=sid, text=text, tokens=[m[0] for m in spans], target=None)
        if target:
            start, end, raw, role, reference = target
            i, = [i for i, m in enumerate(spans) if m.span() == (start, end) and m[0] == raw]
            if role in roles or sig(text) in held_texts:
                raise ValueError("Yinelenen veya ayrımla örtüşen hedef " + sid)
            roles.add(role)
            sentence["target"] = dict(token=i, start=start, end=end, role=role, reference=reference)
        documents[doc].append(sentence)

    for row in records(TRAIN):
        doc, sid = row["document"], row["id"]
        if doc not in DOCS:
            continue
        tokens = row["tokens"]
        target = None
        text = " ".join(t["raw"] for t in tokens)
        if sid in TR:
            line, raw, role = TR[sid]
            idx, = [i for i, t in enumerate(tokens) if t["source_line"] == line]
            t = tokens[idx]
            if t["raw"] != raw or t["quality_status"] != "ORIGINAL" or t["gold"] != t["original_gold"]:
                raise ValueError("TRMOR kaynak konumu değişti " + sid)
            _, start, end = joined_span(tokens, idx)
            target = start, end, raw, role, source_path(t["gold"])["key"]
        add(doc, sid, text, target)

    for doc, meta, tokens in blocks(UD[0]):
        if "IMST:" + str(doc) != IMST:
            continue
        sid, text = meta["sent_id"], meta["text"]
        target = None
        if sid in IMST_ROLES:
            by_id = {t[0]: t for t in tokens}
            first, last = by_id["4"], by_id["5"]
            if (first[1:4] != ["Mustafa", "Mustafa", "PROPN"] or last[1:4] != ["Doğan", "Doğan", "PROPN"]
                    or last[6:8] != ["4", "flat"] or "Case=Nom" not in last[5].split("|")):
                raise ValueError("IMST ad-soyad kaydı değişti " + sid)
            start, end = aligned(text, tokens)["5"]
            target = start, end, last[1], IMST_ROLES[sid], make_path(last[2], last[3], [], last[3])["key"]
        add(IMST, sid, text, target)

    if set(documents) != DOCS or roles != {r[2] for r in TR.values()} | set(IMST_ROLES.values()):
        raise ValueError("Üç TRAIN belgesindeki sekiz konum doğrulanamadı")
    for doc, sentences in documents.items():
        separator = "_" if doc == IMST else "."
        ids = [int(s["sentence"].rsplit(separator, 1)[1]) for s in sentences]
        if ids != sorted(set(ids)):
            raise ValueError("Belge içi kaynak sırası değişti " + doc)
    return documents
