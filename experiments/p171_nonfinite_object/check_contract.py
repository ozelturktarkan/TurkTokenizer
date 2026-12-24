"""Synthetic counterexamples and report accounting. No evaluation of TRAIN rows."""
import json

from experiments.p171_nonfinite_object.pilot import FRAMES, compare, counts, read_json, render
from experiments.p171_nonfinite_object.rule import inspect, object_frames


def check():
    def key(root, pos, events=(), final=None):
        return json.dumps([root, pos, list(events), final or pos], ensure_ascii=False)

    frames = object_frames(read_json(FRAMES))
    owner = key("ekip", "NOUN", [("CASE_GEN", "-")])
    possessive = key("metin", "NOUN", [("POSS_3_SING", "-")])
    accusative = key("metin", "NOUN", [("CASE_ACC", "-")])
    pair = {"poss": possessive, "acc": accusative}
    nominal = [("VN_MA", "NOUN"), ("POSS_3_SING", "-"), ("CASE_DAT", "-")]
    reading = key("oku", "VERB", nominal, "NOUN")
    words = ["ekibin", "metni", "okumasına"]
    inventory = [[owner], list(pair.values()), [reading]]

    def sample(right, right_keys, left=None):
        return inspect(words[:2] + right, 1, [inventory[0] if left is None else left, inventory[1],
                       *right_keys], pair, frames)

    ok = sample(["okumasına"], [[reading]])
    assert ok["withheld"] and ok["local_bonus_before"] == 1 and ok["local_bonus_after"] == 0
    witness, = ok["witnesses"]
    assert (witness["subject_index"], witness["object_index"], witness["predicate_index"]) == (0, 1, 2)
    assert witness["subject_key"] == owner and witness["predicate_key"] == reading
    assert sample(["okumasına"], [[reading]], [])["local_bonus_before"] == 0
    for token, k in [
        ("düşmesine", key("düş", "VERB", nominal, "NOUN")),
        ("okunmasına", key("oku", "VERB", [("PASSIVE", "VERB"), *nominal], "NOUN")),
        ("okuması", key("oku", "VERB", nominal[:-1], "NOUN")),
        ("okumanıza", key("oku", "VERB", [nominal[0], ("POSS_2_PLUR", "-"), nominal[2]], "NOUN")),
        ("okudu", key("oku", "VERB", [("TAM_PAST", "-"), ("AGR_3_SING", "-")])),
        ("okuduğu", key("oku", "VERB", [("PART_DIK", "NOUN"), ("POSS_3_SING", "-")], "NOUN")),
    ]:
        untouched = sample([token], [[k]])
        assert not untouched["withheld"] and untouched["local_bonus_after"] == 1
    for gap in (",", "beni", "dün"):
        assert not sample([gap, "okumasına"], [[], [reading]])["withheld"]
    assert not sample(["okumasına"], [[reading, key("oku", "VERB")]])["withheld"]
    # A lexicalized light verb cannot be inferred from a bare et token or another helper.
    tespit = key("tespit", "NOUN")
    light = key("et", "VERB", [("PART_DIK", "ADJ"), ("ZERO_NOUN", "NOUN"),
                               ("POSS_3_SING", "-"), ("CASE_ACC", "-")], "NOUN")
    assert sample(["tespit", "ettiğini"], [[tespit], [light]])["withheld"]
    assert not sample(["ettiğini"], [[light]])["withheld"]
    assert not sample(["tespit", "okuduğunu"], [[tespit], [reading]])["withheld"]
    plural = key("oku", "VERB", [nominal[0], ("POSS_3_PLUR", "-")], "NOUN")
    loc = key("hal", "NOUN", [("POSS_3_SING", "-"), ("CASE_LOC", "-")])
    assert not sample(["okumaları", "halinde"], [[plural], [loc]])["withheld"]
    assert inspect(["kurul", "ve", *words[:2], "okumaları", "halinde"], 3,
                   [[key("kurul", "NOUN")], [key("ve", "CONJ")], *inventory[:2], [plural], [loc]],
                   pair, frames)["withheld"]

    template = {"id": "fixture", "unit": 2, "document": "doc", "words": words, "index": 1,
                "keys": list(pair.values()), "context_keys": inventory}
    extra = key("metin", "PROPN")
    rows = []
    for side, gold in (("acc", accusative), ("poss", possessive), ("outside", extra)):
        cache = {**template, "gold_key": gold, "keys": [*pair.values(), extra],
                 "context_keys": [inventory[0], [*pair.values(), extra], inventory[2]]}
        prior = {**template, **pair, "reference_key": gold, "reference_side": side, "preferred": possessive,
                 "link": {"class": "clear_genitive"}, "left_word": words[0], "target_word": words[1]}
        row, = compare([prior], [cache], frames)
        rows.append(row)
    assert [r["witnesses"] for r in rows] == [ok["witnesses"]] * 3
    assert [r["group"] for r in rows] == ["main", "main", "outside"]
    suspect = {**prior, "id": "3.272.19", "unit": 16, "words": [words[0], "gündemi", words[2]],
               "target_word": "gündemi", "reference_side": "poss", "reference_key": possessive}
    item = {**cache, "id": suspect["id"], "unit": 16, "words": suspect["words"], "gold_key": possessive}
    isolated, = compare([suspect], [item], frames)
    assert isolated["group"] == "suspect" and isolated["reference_side"] == "poss"
    assert isolated["review_reading"] == "acc"
    summary = counts(rows[:2])
    assert summary["before"] == 2 and summary["after"] == 0
    assert summary["withheld_poss"] == summary["withheld_acc"] == 1
    stub = {k: counts([]) for k in ("main", "suspect", "outside", "main_outside_review")}
    assert "Şüpheli" in render({"train": stub, "heldout": stub}, {"train": [], "heldout": []})
