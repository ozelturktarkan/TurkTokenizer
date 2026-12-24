from collections import defaultdict

from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p208_context_signals.lexicon import UD, fingerprint, lower
from experiments.p209_person_witness.evidence import original_tag
from experiments.p214_given_transfer.transfer import extract
from morphology_p21 import source_path


def joined_span(tokens, index):
    words = [t["raw"] for t in tokens]
    start = sum(len(w) + 1 for w in words[:index])
    return " ".join(words), start, start + len(words[index])


def examples(config, panel_docs, plan):
    donor, yes, no = (config[k] for k in ("witness", "positive", "negative"))
    documents = {x["document"] for x in (donor, yes, no)}
    held = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    if len(documents) != 3 or documents & (panel_docs | held):
        raise ValueError("Tanık, hedef, panel veya değerlendirme belgeleri çakışıyor")
    outside = set(plan["context_by_id"].values())
    marks = defaultdict(set)
    witness = positive = negative = None
    for row in records(TRAIN):
        doc, sid, tokens = row["document"], row["id"], row["tokens"]
        if doc not in documents and doc not in panel_docs:
            continue
        text = " ".join(t["raw"] for t in tokens)
        mark = fingerprint(text)
        if mark:
            marks[doc].add(mark)
        if (doc, sid) == (donor["document"], donor["sentence"]):
            hit = extract(tokens, donor["first_line"])
            if (not hit or (hit["first"], hit["surname"], hit["role"]) != ("ali", "acar", "başkan")
                    or sig(text) in outside or witness is not None):
                raise ValueError("Ali Acar TRAIN tanığı doğrulanamadı")
            witness = dict(**hit, document=doc, sentence=sid, text=text)
        if (doc, sid) == (no["document"], no["sentence"]):
            i = next(i for i,t in enumerate(tokens) if t["source_line"] == no["target_line"])
            text, start, end = joined_span(tokens, i)
            # These annotations define the evaluation reference only.
            if (sig(text) in outside or negative is not None or tokens[i]["raw"] != "Dürüst"
                    or "Prop" not in original_tag(tokens[i]) or "A1sg" not in original_tag(tokens[-2])
                    or tokens[-2]["raw"] != "konuştum" or tokens[0]["raw"] != "Ben"):
                raise ValueError("Ali Dürüst karşı örneği doğrulanamadı")
            negative = dict(document=doc, sentence=sid, text=text, start=start, end=end,
                            reference=source_path(tokens[i]["gold"])["key"], expected_actor=None)
    for doc, meta, tokens in blocks(UD[0]):
        if "IMST:" + str(doc) != yes["document"]:
            continue
        text = meta["text"]
        mark = fingerprint(text)
        if mark:
            marks[yes["document"]].add(mark)
        if meta["sent_id"] != yes["sentence"]:
            continue
        index = {t[0]:t for t in tokens}
        last = index[yes["target_token"]]
        first, verb = index[last[6]], index[index[last[6]][6]]
        if (last[3] != "PROPN" or last[7] != "flat" or "Case=Gen" not in last[5].split("|")
                or first[1:4] != ["Ali", "Ali", "PROPN"] or first[7] != "nsubj"
                or verb[1:4] != ["dediği", "de", "VERB"] or "VerbForm=Part" not in verb[5].split("|")
                or sig(text) in outside or positive is not None):
            raise ValueError("IMST özne ve tamlayan referansı doğrulanamadı")
        start, end = aligned(text, tokens)[last[0]]
        positive = dict(document=yes["document"], sentence=meta["sent_id"], text=text,
                        start=start, end=end, reference=source_path(last[2]+"+Noun+Prop+A3sg+Pnon+Gen")["key"],
                        expected_actor=lower(verb[1]), arcs=[last[:8], first[:8], verb[:8]])
    if witness is None or positive is None or negative is None or marks.keys() != panel_docs | documents:
        raise ValueError("Kayıtlı TRAIN belgeleri veya iki hedef bulunamadı")
    prior = set().union(*(marks[d] for d in panel_docs))
    overlap = {d + "/panel": len(marks[d] & prior) for d in documents}
    for d in documents:
        for other in sorted(documents):
            if d < other:
                overlap[d + "/" + other] = len(marks[d] & marks[other])
    if any(overlap.values()):
        raise ValueError("Belgeler normalize cümle paylaşıyor " + str(overlap))
    return witness, [positive, negative], overlap
