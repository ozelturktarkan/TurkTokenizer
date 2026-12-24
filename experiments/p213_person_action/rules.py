"""Local actor evidence for a masked surname. Candidate paths come from P208."""
from collections import defaultdict
import json

from experiments.p180_bulk_admission.run import records, sig
from experiments.p181_path_support.support import TRAIN
from experiments.p192_person_context.syntax import NON_NAMES, entity_head
from experiments.p208_context_signals.lexicon import NAMES, fingerprint, lower, unmark
from experiments.p209_person_witness.evidence import original_tag


# These surface forms distinguish active third-person predicates and participles
# from passive or first-person homographs. This pilot covers a finite vocabulary.
FINITE = frozenset("konuştu açıkladı belirtti bildirdi dedi söyledi anlattı yanıtladı yazdı imzaladı seslendirdi".split())
RELATIVE = frozenset("çalıştırdığı yönettiği yazdığı imzaladığı anlattığı söylediği belirttiği "
                     "seslendirdiği hazırladığı bestelediği oynadığı çektiği".split())
OTHER_PERSON = frozenset("oynadık çektim söyledim konuştuk imzaladım anlattım".split())
WINDOW_VERBS = FINITE | RELATIVE | OTHER_PERSON
STOPS = {".", "!", "?", "…"}
NAME_BOUNDARY = STOPS | {":", ";"}


def given_names():
    return {lower(s.split()[0]) for s in NAMES.read_text(encoding="utf8").splitlines()
            if s.split() and s.split()[0].isalpha()}


def pair_bank(rows, wanted, plan):
    # Keep candidate counts and duplicate checks separate from the target gold.
    panel_docs = {r["document"] for r in rows}
    held_docs = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    if panel_docs & held_docs:
        raise ValueError("Panel belgesi CALIB/DEV ile örtüşüyor")
    held_text = set(plan["context_by_id"].values())
    by_text = defaultdict(set)
    found_docs = set()
    donors = defaultdict(list)
    for s in records(TRAIN):
        doc, tokens = s["document"], s["tokens"]
        if doc in held_docs:
            continue
        text = " ".join(t["raw"] for t in tokens)
        mark = fingerprint(text)
        if not mark:
            continue
        by_text[mark].add(doc)
        if doc in panel_docs:
            found_docs.add(doc)
            continue
        for first, last in zip(tokens, tokens[1:]):
            name = lower(first["raw"])
            if name not in wanted or not first["raw"].istitle() or not last["raw"][:1].isupper():
                continue
            a, b = original_tag(first), original_tag(last)
            if ("Prop" not in a or "Prop" not in b or name != lower(a[0])
                    or lower(b[0]) not in wanted[name] or sig(text) in held_text):
                continue
            donors[name, lower(b[0])].append((doc, s["id"]))
    if found_docs != panel_docs:
        raise ValueError("Panel belgesi TRAIN kaynağında bulunamadı")
    blocked = set()
    for docs in by_text.values():
        if docs & panel_docs:
            blocked.update(docs - panel_docs)
    return {p: sorted(set(w for w in mentions if w[0] not in blocked)) for p, mentions in donors.items()}


def candidates(left, pool):
    if not left or not pool["noun"] or not left[-1].isalpha():
        return {}
    first = lower(left[-1])
    if first in NON_NAMES or entity_head(first):
        return {}
    paths = {}
    for key in pool["proper"]:
        stem, pos, events, final = json.loads(key)
        if pos == final == "PROPN" and stem not in NON_NAMES and not entity_head(stem):
            paths[key] = (first, stem)
    return paths


def attachment(left, right, morph):
    tail = tuple(unmark(t) for t in right)
    if not tail:
        return None
    verb = tail[0]
    if verb in RELATIVE and len(tail) >= 2 and tail[1].isalpha():
        # A bare nominal head follows the relative. A clause-final finite verb,
        # noun with a possessor suffix, or an intervening subject cannot fill this slot.
        head = tail[1]
        capitalized = ("İ" if head[0] == "i" else head[0].upper()) + head[1:]
        readings = (*morph(head), *morph(capitalized))
        if any(pos == final and pos in {"NOUN", "PROPN"} and not events
               for _, pos, final, events in readings):
            return "genitive_relative", ("CASE_GEN",), verb
    if verb in FINITE and (len(tail) == 1 or tail[1] in STOPS | {":"}):
        # Restrict the finite pattern to a local clause onset. A preceding
        # argument can make the name the object of a naming or reporting verb.
        if len(left) == 1 or left[-2] in NAME_BOUNDARY:
            return "finite_subject", (), verb
    return None


def decide(previous, left, right, pool, names, donors, morph):
    paths = candidates(left, pool)
    clue = dict(nearby=None, link=None, verb=None, first=None, name_sources={}, reason="kapsam dışında")
    if previous[0] != "abstain" or not paths:
        return previous, previous, clue
    first = next(iter(paths.values()))[0]
    clue["first"] = first
    link = attachment(left, right, morph)
    nearby = next((unmark(t) for t in right[:8] if unmark(t) in WINDOW_VERBS), None)
    clue.update(nearby=nearby, link=link[0] if link else None, verb=link[2] if link else None)
    eligible = []
    for key, pair in paths.items():
        witnesses = donors.get(pair, [])
        if first in names or witnesses:
            eligible.append(key)
            clue["name_sources"][pair[1]] = dict(given_dictionary=first in names, documents=witnesses)
    loose = ["PROPN", sorted(eligible)] if eligible and nearby else previous
    if not eligible or not link:
        clue["reason"] = "ön ad veya ad çifti tanığı yok" if not eligible else "yerel özne bağı yok"
        return loose, previous, clue
    compatible = [k for k in eligible if json.loads(k)[2] == [[e, "-"] for e in link[1]]]
    if len(compatible) == 1 and len(pool["proper"][compatible[0]]) == 1 and pool["proper"][compatible[0]][0]:
        clue["reason"] = "ad, eylem ve tek fiziksel yol uyumlu"
        return loose, ["PROPN", compatible], clue
    clue["reason"] = "özne için tek fiziksel kök ve ek yolu yok"
    return loose, previous, clue
