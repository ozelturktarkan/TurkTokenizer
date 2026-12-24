from pathlib import Path

from experiments.p198_input_lm.run import verified
from experiments.p208_context_signals.signals import view
from experiments.p218_person_alias import pilot as p218
from experiments.p218_person_alias import rules as original
from experiments.p218_person_alias.source import EXPECTED_IDS
from morphology_p21 import make_path
from stable_p21 import ROOT, digest
from .rules import mask_titles, other_pairs, person_link
from .source import examples


BASE = Path(__file__).resolve().parent
ARCHIVE = p218.BASE / "runs/20261206T205427763845Z"
OUTPUTS = p218.OUTPUTS
EXPECTED_LINKS = {
    "yılmaz": dict(title="divan başkanı", peer="Talat", position="soyadı"),
    "doğan": dict(title="milletvekili", peer="Mustafa", position="soyadı"),
}
OTHER_PERSON = dict(title="grup başkanı", first="İpek", surname="İlter")


def verify():
    prep = BASE / "preparation.json"
    for filename, sha in p218.names.read(prep)["inputs"].items():
        if digest(ROOT / filename) != sha:
            raise ValueError("P219 girdisi değişti " + filename)
    verified(ARCHIVE / "receipt.json", p218.verify(), OUTPUTS)
    return digest(prep)


def prior_panel():
    read_rows = p218.previous.parent.archived
    p217 = read_rows(p218.ARCHIVE / "decisions.jsonl")
    trace = read_rows(ARCHIVE / "decisions.jsonl")
    old = [r for r in trace if r["group"] in {"P214", "P215", "P216", "P217"}]
    def positions(rows):
        return {(r["group"], r["sentence"], r.get("token"), r["word"]) for r in rows}
    if len(old) != 317 or positions(old) != positions(p217) or len(positions(old)) != 317:
        raise ValueError("317 koruma konumunun kimlikleri uyuşmuyor")
    result = p218.names.read(ARCHIVE / "result.json")
    focus = result["focus"]
    if (not result["full_success"] or len(focus) != 6
            or [r for r in trace if r["group"] in {"positive","negative","reference"}] != focus):
        raise ValueError("P218'in altı karşılaştırma kaydı doğrulanamadı")
    return result, old, {r["document"] for r in [*p217, *focus]}


def measure(row, lookup):
    word = row["word"]
    left, right = view(row["text"], row["start"], row["end"], word)
    paths, complete = lookup(word.capitalize(), True)
    closed, closed_complete = lookup(word.capitalize(), False)
    old = original.person_link(left, right)
    link = person_link(left, right)
    masked_left, masked_right = mask_titles(left), mask_titles(right)
    masked = person_link(masked_left, masked_right)
    # Only the target stem and observable text enter the three paired arms.
    old_ids = original.propose(word, old, paths, complete)
    ids = original.propose(word, link, paths, complete)
    masked_ids = original.propose(word, masked, paths, complete)
    closed_ids = original.propose(word, link, closed, closed_complete)
    raw = row["text"][row["start"]:row["end"]]
    anchor, anchor_complete = lookup(raw, True)
    key = make_path(word, "PROPN", [], "PROPN")["key"]
    return dict(old_link=old, link=link, masked_link=masked,
                other_pairs=other_pairs(left,right), masked_other_pairs=other_pairs(masked_left,masked_right),
                old_ids=old_ids, proposed_ids=ids, masked_ids=masked_ids, closed_ids=closed_ids,
                candidate_ids=paths.get(key, []), closed_candidates=closed.get(key, []),
                reference=row["reference"], original_ids=anchor.get(row["reference"], []),
                exact_original=bool(ids and anchor_complete and key == row["reference"]
                                    and anchor.get(key) == [ids]),
                complete=complete and closed_complete and anchor_complete)


def focus_verdict(row, arm):
    expected = [EXPECTED_IDS[row["word"]]]
    controls = (arm["complete"] and arm["candidate_ids"] == [expected] and not arm["closed_candidates"]
                and not arm["old_link"] and not arm["old_ids"] and not arm["closed_ids"]
                and not arm["masked_link"] and not arm["masked_ids"])
    if row["group"] == "person":
        return bool(controls and arm["link"] == EXPECTED_LINKS[row["word"]]
                    and arm["proposed_ids"] == expected and arm["exact_original"])
    # The source marks the organisation component PROPN too. Abstention
    # specifically concerns the person channel, even with a matching root ID.
    return bool(controls and arm["original_ids"] == [expected] and not arm["link"]
                and not arm["proposed_ids"] and OTHER_PERSON in arm["other_pairs"]
                and OTHER_PERSON not in arm["masked_other_pairs"])


def execute(out, tick):
    parent, archive, docs = prior_panel()
    tick("Üç TRAIN belgesi, hedef aralıkları ve belge ayrımı")
    rows = examples(docs, p218.names.read(p218.names.parent.p209.PLAN))
    runtime = p218.names.tokenizer()
    components = dict(a1=runtime.a1_contract_id, a3=runtime.scorer.model_id, gate=runtime.gate.model_id)
    if components != parent["baseline"]:
        raise ValueError("P185 bileşen kimlikleri değişti")
    lookup = p218.pools(runtime)
    tick("Hedefe bağlanan unvan, maskeli unvan ve donmuş fiziksel yollar")
    focus = []
    for row in rows:
        arm = measure(row, lookup)
        focus.append(dict(**row, observation=arm, passed=focus_verdict(row, arm)))
    tick("P218 kişi, sıfat, fiilimsi ve Hakan kararları ile önceki panel")
    replay = []
    for saved in parent["focus"]:
        arm = measure(saved, lookup)
        preserved = (arm["complete"] and arm["old_link"] == arm["link"] == saved["link"]
                     and arm["old_ids"] == arm["proposed_ids"] == saved["proposed_ids"]
                     and arm["masked_ids"] == saved["without_title_ids"] and arm["masked_link"] == saved["no_title_link"]
                     and arm["closed_ids"] == saved["closed_ids"] and arm["exact_original"] == saved["exact_original"]
                     and arm["candidate_ids"] == saved["after_paths"].get(saved["hypothesis_key"], [])
                     and arm["original_ids"] == saved["original_proper_ids_for_reference"])
        replay.append(dict(group="P218", role=saved["group"], sentence=saved["sentence"], word=saved["word"],
                           source_label=saved["source_label"], observation=arm, preserved=preserved))
    # Both pilots use the same two-stem allowlist. Check actual archived
    # spellings before inheriting out-of-scope production decisions.
    scope_hits = sum(r["word"] in original.ACTIVE for r in archive)
    guards = dict(parent["guards"], scope_hits=scope_hits)
    protected = (parent["protected"] and all(r["preserved"] for r in replay) and scope_hits == 0
                 and guards["unchanged"] == guards["rows"] == 317 and guards["common_unchanged"] == 208)
    with (out / "decisions.jsonl").open("w", encoding="utf8") as stream:
        for record in [*focus, *replay, *archive]:
            p218.previous.parent.emit(stream, record)
    return dict(focus=focus, replay=replay, baseline=components, guards=guards, protected=protected,
                full_success=bool(all(r["passed"] for r in focus) and protected))
