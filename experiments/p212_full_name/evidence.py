"""Look up normalized two-word names in other identifiable TRAIN documents."""
import json
import re
from collections import Counter, defaultdict

from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p182_object_scope.training import blocks
from experiments.p208_context_signals.lexicon import UD, fingerprint, lower, unmark
from experiments.p209_person_witness.evidence import original_tag


CHAINS = {"banka": [["POSS_3_SING", "-"], ["CASE_DAT", "-"]], "sokak": [["CASE_LOC", "-"]]}
LEFT_WORD = re.compile(r"(?<![\w'’])([^\W\d_]+)[ \t]+\Z")


def query(prefix, pool):
    match = LEFT_WORD.search(lower(prefix))
    if not match or not pool["noun"] or len(pool["proper"]) != 1:
        return None
    key, paths = next(iter(pool["proper"].items()))
    lemma, pos, events, final = json.loads(key)
    if pos != "PROPN" or final != pos or CHAINS.get(lemma) != events or len(paths) != 1 or not paths[0]:
        return None
    return ((match[1], lemma), key)


def donor_pair(left, head, lemma, wanted):
    # Keep the lexical -sı in the bank name even when the donor has a different case.
    lemma = lower(lemma)
    if lemma == "bankası":
        lemma = "banka"
    if lemma not in CHAINS or not left.isalpha():
        return None
    form = unmark(head)
    if lemma == "banka" and not form.startswith("bankası"):
        return None
    pair = (lower(left), lemma)
    return pair if pair in wanted else None


def reading(left, head, proper):
    if proper and left[:1].isupper() and head[:1].isupper():
        return "proper"
    if not proper and head.islower():
        return "common"
    return None


def trmor_hits(tokens, wanted):
    for left, head in zip(tokens, tokens[1:]):
        tag = original_tag(head)
        if not tag or "Noun" not in tag[1:]:
            continue
        a, b = left["raw"], head["raw"]
        pair = donor_pair(a, b, tag[0], wanted)
        kind = reading(a, b, "Prop" in tag[1:])
        if pair and kind:
            yield pair, kind, a + " " + b


def ud_hits(tokens, wanted):
    tokens = [t for t in tokens if t[0].isdigit()]
    for left, head in zip(tokens, tokens[1:]):
        if head[3] not in {"PROPN", "NOUN"}:
            continue
        pair = donor_pair(left[1], head[1], head[2], wanted)
        kind = reading(left[1], head[1], head[3] == "PROPN")
        linked = ((left[6] == head[0] and left[7].split(":")[0] in {"flat", "compound", "nmod", "amod"})
                  or (head[6] == left[0] and head[7].split(":")[0] in {"flat", "compound", "nmod", "amod"}))
        if pair and kind and linked:
            yield pair, kind, left[1] + " " + head[1]


def collect(rows, wanted, plan, tick):
    panel_docs = {r["document"] for r in rows}
    panel_text = {fingerprint(r["text"]) for r in rows}
    held_docs = set(plan["dev_documents"] + plan["fit_documents"] + plan["threshold_documents"])
    held_text = set(plan["context_by_id"].values())
    if panel_docs & held_docs:
        raise ValueError("Hedef belgeler TRAIN dışında")
    target_text = defaultdict(set)
    found = set()
    for sent in records(TRAIN):
        doc = sent["document"]
        if doc in panel_docs:
            found.add(doc)
            mark = fingerprint(" ".join(t["raw"] for t in sent["tokens"]))
            if mark:
                target_text[mark].add(doc)
    if found != panel_docs:
        raise ValueError("Hedef belgeler TRAIN kaynağında bulunamadı")

    bank, overlap = defaultdict(list), defaultdict(set)
    def add(corpus, doc, sid, text, mentions):
        mark = fingerprint(text)
        if not mark:
            return
        group = (corpus, doc)
        if doc and mark in target_text:
            overlap[group].update(target_text[mark])
        for pair, kind, phrase in mentions:
            if mark in panel_text:
                exclusion = "panel_sentence"
            elif sig(text) in held_text:
                exclusion = "calib_dev_sentence"
            elif not doc:
                exclusion = "missing_document"
            else:
                exclusion = ""
            bank[pair].append(dict(corpus=corpus, document=doc, sentence=sid, phrase=phrase,
                                   kind=kind, exclusion=exclusion))
    tick("trmor TRAIN içinde tam adlar ve aynı yazımlı cins isim tanıkları")
    for sent in records(TRAIN):
        if sent["document"] not in held_docs:
            tokens = sent["tokens"]
            add("trmor", sent["document"], sent["id"], " ".join(t["raw"] for t in tokens),
                trmor_hits(tokens, wanted))
    for path in UD:
        tick(path.parent.name + " TRAIN içinde sözdizimsel olarak bağlı tam adlar")
        for doc, meta, tokens in blocks(path):
            add(path.parent.name, doc, meta["sent_id"], meta["text"], ud_hits(tokens, wanted))
    return bank, overlap


def evidence_for(pair, target_doc, bank, overlap):
    eligible = {"proper": [], "common": []}
    excluded = Counter()
    for w in bank.get(pair, ()):
        group = w["corpus"], w["document"]
        reason = w["exclusion"]
        if not reason and group == ("trmor", target_doc):
            reason = "same_document"
        if not reason and target_doc in overlap.get(group, ()):
            reason = "overlapping_document"
        if reason:
            excluded[reason] += 1
        else:
            eligible[w["kind"]].append(w)
    return eligible, excluded
