from collections import defaultdict

from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import aligned, blocks
from experiments.p208_context_signals.lexicon import UD, fingerprint, lower
from experiments.p214_given_transfer.transfer import extract
from morphology_p21 import make_path


def target_row(doc, meta, tokens, target_token):
    # IMST supplies the reference and the evaluation span. The decision function
    # receives only the masked surface context, candidate inventory and donor.
    by_id = {t[0]:t for t in tokens}
    last = by_id[target_token]
    first = by_id[last[6]]
    verb = by_id[first[6]]
    modifier = by_id[str(int(verb[0])-1)]
    if (last[1:4] != ["Karamutlu", "Karamutlu", "PROPN"] or "Case=Nom" not in last[5].split("|")
            or last[7] != "flat" or first[1:4] != ["Mehmet", "Mehmet", "PROPN"] or first[7] != "nsubj"
            or verb[1:4] != ["konuştu", "konuş", "VERB"] or verb[7] != "root"
            or not {"Person=3", "Number=Sing", "Tense=Past"}.issubset(verb[5].split("|"))
            or modifier[1] != "şöyle" or modifier[6:8] != [verb[0], "advmod"]):
        raise ValueError("IMST özne, ad-soyad veya çekimli fiil referansı uyuşmuyor")
    start, end = aligned(meta["text"], tokens)[last[0]]
    return dict(document=doc, sentence=meta["sent_id"], text=meta["text"], start=start, end=end,
                reference=make_path(last[2], "PROPN", [], "PROPN")["key"],
                predicate=lower(verb[1]), offset=int(verb[0])-int(last[0])-1,
                arcs=[t[:8] for t in (last, first, modifier, verb)])


def load(config, prior_docs, archived_witness, plan):
    target = config["target"]
    donor = archived_witness["document"]
    new = {donor, target["document"]}
    held = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    if len(new) != 2 or new & (prior_docs | held):
        raise ValueError("Tanık, hedef veya önceki hedef belgeleri çakışıyor")
    outside = set(plan["context_by_id"].values())
    marks = defaultdict(set)
    witness = row = None
    for sent in records(TRAIN):
        doc = sent["document"]
        if doc != donor and doc not in prior_docs:
            continue
        text = " ".join(t["raw"] for t in sent["tokens"])
        fp = fingerprint(text)
        if fp:
            marks[doc].add(fp)
        if doc == donor and sent["id"] == archived_witness["sentence"]:
            hit = extract(sent["tokens"], archived_witness["line"])
            if not hit or witness or sig(text) in outside:
                raise ValueError("P216 ön ad tanığı doğrulanamadı")
            witness = dict(**hit, document=doc, sentence=sent["id"])
    for raw_doc, meta, tokens in blocks(UD[0]):
        doc = "IMST:" + str(raw_doc)
        if doc != target["document"] and doc not in prior_docs:
            continue
        fp = fingerprint(meta["text"])
        if fp:
            marks[doc].add(fp)
        if doc == target["document"] and meta["sent_id"] == target["sentence"]:
            if row or sig(meta["text"]) in outside:
                raise ValueError("IMST hedef cümlesi tek ve ayrı olmalı")
            row = target_row(doc, meta, tokens, target["token"])
    if witness != archived_witness or not row or set(marks) != new | prior_docs:
        raise ValueError("P216 tanığı veya kayıtlı TRAIN belgeleri uyuşmuyor")
    panel = set().union(*(marks[d] for d in prior_docs))
    overlap = {doc + "/panel":len(marks[doc] & panel) for doc in sorted(new)}
    overlap["tanık/hedef"] = len(marks[donor] & marks[target["document"]])
    if any(overlap.values()):
        raise ValueError("Belgeler normalize cümle paylaşıyor " + str(overlap))
    return witness, row, overlap
