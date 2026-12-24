"""Verify the registered TRAIN witnesses and change only P213's first-name evidence."""
from experiments.p180_bulk_admission.run import sig
from experiments.p208_context_signals.lexicon import fingerprint, lower
from experiments.p209_person_witness.evidence import ROLES, original_tag
from experiments.p213_person_action.rules import candidates, decide


def extract(tokens, line):
    for title, first, last in zip(tokens, tokens[1:], tokens[2:]):
        if first["source_line"] != line:
            continue
        role, a, b = map(original_tag, (title, first, last))
        if not role or not a or not b:
            return None
        if (lower(role[0]) not in ROLES or not {"Noun", "Nom"}.issubset(role[1:])
                or not {"Noun", "Prop", "Pnon", "Nom"}.issubset(a[1:])
                or not {"Noun", "Prop"}.issubset(b[1:])
                or not first["raw"].isalpha() or not first["raw"].istitle()
                or lower(first["raw"]) != lower(a[0]) or not last["raw"][:1].isupper()):
            return None
        return dict(first=lower(a[0]), surname=lower(b[0]), role=lower(role[0]), line=line,
                    phrase=" ".join(t["raw"] for t in (title, first, last)))
    return None


def collect(source, panel_docs, plan, donor_doc, locations):
    held = set(plan["fit_documents"] + plan["threshold_documents"] + plan["dev_documents"])
    if panel_docs & held:
        raise ValueError("Panel belgesi CALIB/DEV içinde")
    held_signatures = set(plan["context_by_id"].values())
    panel_text, donor_text, seen_docs = set(), set(), set()
    mentions, rejected = [], {}
    for row in source:
        doc, sid = row["document"], row["id"]
        if doc != donor_doc and doc not in panel_docs:
            continue
        text = " ".join(t["raw"] for t in row["tokens"])
        mark = fingerprint(text)
        if doc in panel_docs:
            seen_docs.add(doc)
            if mark:
                panel_text.add(mark)
        if doc != donor_doc:
            continue
        if mark:
            donor_text.add(mark)
        if sid not in locations:
            continue
        witness = extract(row["tokens"], locations[sid])
        if not witness:
            rejected[sid] = "özgün unvan ve ad-soyad etiketleri doğrulanamadı"
        elif sig(text) in held_signatures:
            rejected[sid] = "CALIB/DEV ile aynı cümle"
        else:
            mentions.append(dict(**witness, document=doc, sentence=sid))
    if seen_docs != panel_docs:
        raise ValueError("TRAIN içinde tüm panel belgeleri bulunamadı")
    shared = len(donor_text & panel_text)
    doc_reason = ""
    if donor_doc in panel_docs or donor_doc in held or not donor_doc:
        doc_reason = "tanık belgesi ayrılmamış"
    elif shared:
        doc_reason = "tanık belgesi panelle cümle paylaşıyor"
    if doc_reason:
        rejected.update({w["sentence"]: doc_reason for w in mentions})
        mentions = []
    for sid in set(locations) - {w["sentence"] for w in mentions} - rejected.keys():
        rejected[sid] = "tanık kaydı bulunamadı"
    return dict(mentions=mentions, documents=sorted({w["document"] for w in mentions}),
                shared_sentences=shared, rejected=rejected)


def project(row, left, right, pool, witnesses, morph):
    before = row["current"]
    paths = candidates(left, pool)
    other_names = list(paths.values())
    usable = [w for w in witnesses if other_names and w["document"] != row["document"]
              and w["first"] == other_names[0][0] and all(w["surname"] != stem for _, stem in other_names)]
    archived = row["evidence"]
    clue = dict(first=archived["first"], link=archived["link"], verb=archived["verb"],
                nearby=archived["nearby"], reason=archived["reason"], witnesses=[])
    if before[0] != "abstain" or not usable:
        return row["window"], before, clue
    # Add only the first name. Do not pass a witness for any target surname.
    window, current, new_clue = decide(before, left, right, pool, {usable[0]["first"]}, {}, morph)
    for field in ("first", "link", "verb", "nearby"):
        if new_clue[field] != archived[field]:
            raise ValueError("P213 eylem veya ön ad adayı değişti: " + field)
    clue.update(reason=new_clue["reason"], witnesses=usable)
    return window, current, clue
