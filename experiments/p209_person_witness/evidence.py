"""Title/occupation evidence for an existing P208 person vote."""
from collections import defaultdict

from experiments.p192_person_context.syntax import TITLES as SURFACE_TITLES
from experiments.p208_context_signals.lexicon import TITLES, UD, fingerprint, lower
from experiments.p208_context_signals.signals import view
from experiments.p182_object_scope.training import blocks
from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN


ROLES = TITLES | SURFACE_TITLES | set(
    "öğretmen bakan ekonomist mühendis hekim mimar hakim hâkim savcı diplomat kaptan subay astsubay "
    "psikolog sosyolog tarihçi akademisyen araştırmacı milletvekili vali rektör".split())
LOCAL_ROLES = ROLES | {"bakanı", "ekonomisti", "öğretmeni", "hekimi", "mühendisi", "mimarı"}


def first_name(raw):
    return raw.isalpha() and raw.istitle()


def adjacent_head(role, name):
    return ((role[6] == name[0] and role[7] in {"nmod", "appos", "flat", "compound"}) or
            (name[6] == role[0] and name[7] in {"nmod", "appos", "flat", "compound"}))


def ud_mentions(tokens):
    tokens = [t for t in tokens if t[0].isdecimal()]
    for role, first, last in zip(tokens, tokens[1:], tokens[2:]):
        lemma = lower(role[2])
        if lemma not in ROLES or role[3] not in {"NOUN", "PROPN"} or not adjacent_head(role, first):
            continue
        if (first[3] != "PROPN" or not first_name(first[1]) or lower(first[1]) != lower(first[2])
                or last[3] != "PROPN"):
            continue
        flat = ((last[6] == first[0] and last[7].split(":")[0] == "flat") or
                (first[6] == last[0] and first[7].split(":")[0] == "flat"))
        if flat:
            yield lower(first[1]), lemma, " ".join(t[1] for t in (role, first, last))


def original_tag(token):
    tag = token.get("gold")
    if tag and tag == token.get("original_gold") and token.get("quality_status") == "ORIGINAL" and "^DB" not in tag:
        return tag.split("+")
    return []


def trmor_mentions(tokens):
    for role, first, last in zip(tokens, tokens[1:], tokens[2:]):
        if not first_name(first["raw"]) or not last["raw"][:1].isupper():
            continue
        role_tag, first_tag, last_tag = map(original_tag, (role, first, last))
        if (not role_tag or lower(role_tag[0]) not in ROLES or "Noun" not in role_tag[1:] or "Nom" not in role_tag[1:]
                or "Prop" not in first_tag[1:] or "Prop" not in last_tag[1:]
                or lower(first["raw"]) != lower(first_tag[0])):
            continue
        yield lower(first["raw"]), lower(role_tag[0]), " ".join(t["raw"] for t in (role, first, last))


def collect(rows, plan, tick):
    panel_docs = {r["document"] for r in rows}
    panel_text = {fingerprint(r["text"]) for r in rows}
    held_docs = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    held_text = set(plan["context_by_id"].values())
    if panel_docs & held_docs:
        raise ValueError("P208 panel belgesi CALIB/DEV ile kesişiyor")
    # Use full target documents, not just their seven active positions. Corpus
    # IDs are namespaced; cross-corpus duplicates are detected by sentence text.
    target_docs = defaultdict(set)
    found_docs = set()
    for sent in records(TRAIN):
        doc = sent["document"]
        if doc in panel_docs:
            text = " ".join(t["raw"] for t in sent["tokens"])
            token = fingerprint(text)
            if token:
                target_docs[token].add(doc)
            found_docs.add(doc)
    if found_docs != panel_docs:
        raise ValueError("Hedef belgelerin tamamı TRAIN içinde bulunamadı")
    bank, overlap = defaultdict(list), defaultdict(set)

    def consume(corpus, doc, sid, text, mentions):
        group = corpus + ":" + (doc or "*")
        mark = fingerprint(text)
        if not mark:
            return
        overlap[group].update(target_docs.get(mark, ()))
        if mark in panel_text:
            return
        hits = list(mentions)
        if hits and sig(text) not in held_text:
            for first, role, phrase in hits:
                bank[first].append(dict(corpus=corpus, document=doc, group=group, sentence=sid,
                                        role=role, phrase=phrase))

    tick("trmor TRAIN belgelerinde unvan ve iki özgün özel ad etiketi")
    for sent in records(TRAIN):
        doc = sent["document"]
        if doc not in held_docs:
            tokens = sent["tokens"]
            consume("trmor", doc, sent["id"], " ".join(t["raw"] for t in tokens), trmor_mentions(tokens))
    for path in UD:
        corpus = path.parent.name
        tick(corpus + " TRAIN içinde unvanın ada sözdizimsel bağlanması")
        for doc, meta, tokens in blocks(path):
            consume(corpus, doc, meta["sent_id"], meta["text"], ud_mentions(tokens))
    return bank, overlap


def witnesses(text, start, end, word, doc, previous, bank, overlap):
    """The caller supplies archived evidence and context, never a reference label."""
    if previous["stance"] != "PROPN":
        return [], [], []
    left, right = view(text, start, end, word)
    local, external, unassigned = [], [], []
    for clue in previous["evidence"]:
        anchor = tuple(clue["anchor"].split())
        if clue["basis"] == "sağda hitap" and right[:1] == anchor:
            local.append(dict(role=anchor[0], phrase=word + " " + anchor[0]))
        if clue["basis"] not in {"unvan", "ad sözlüğü"} or not anchor or left[-len(anchor):] != anchor:
            continue
        before = left[:-len(anchor)]
        if before and lower(before[-1]) in LOCAL_ROLES:
            local.append(dict(role=before[-1], phrase=" ".join((before[-1], *anchor, word))))
        for w in bank.get(lower(anchor[0]), ()):
            if (w["corpus"] == "trmor" and w["document"] == doc) or doc in overlap.get(w["group"], ()):
                continue
            (external if w["document"] else unassigned).append(w)
    return local, external, unassigned
