"""Only synthetic decisions and source metadata are checked during preparation."""
import io
import json
from unittest.mock import patch

from . import pilot
from .roles import decide


def check():
    text = "Ece Kaya’nın ikram ettiği çayın tadına baktık."
    row = dict(text=text, document="T", sentence="T.1", start=4, end=12,
               relative_offset=0, matrix_offset=3)
    witness = dict(document="D", first="ece", surname="demir")
    relative = dict(root="et", root_pos="VERB", final_pos="ADJ",
                    events=[["PART_DIK", "ADJ"], ["POSS_3_SING", "-"]])
    main = dict(root="bak", root_pos="VERB", final_pos="VERB",
                events=[["TAM_PAST", "-"], ["AGR_1_PLUR", "-"]])
    def readings(word):
        return {"ettiği":[relative], "baktık":[main]}.get(word, [])
    key = json.dumps(["kaya", "PROPN", [["CASE_GEN","-"]], "PROPN"], separators=(",", ":"))
    row["reference"] = key
    proper = {key:[[10,20]]}
    tail = ("ikram", "ettiği", "çayın", "tadına", "baktık", ".")
    def project(right=tail, donor=witness, paths=proper, word="kayanın", complete=True, reader=readings):
        return decide(pilot.ABSTAIN, word, ("Ece",), right, "T", donor, paths, complete, reader)
    d = project()
    assert d["current"] == ["PROPN", [key]] and d["relative"]["actor"] == "surname"
    assert d["matrix"] == dict(phrase="tadına baktık", actor="first_person_plural", offset=3)
    for w in (None, dict(witness, first="ada"), dict(witness, surname="kaya"), dict(witness, document="T")):
        neg = project(donor=w)
        assert neg["current"] == pilot.ABSTAIN and neg["relative"] is None and neg["matrix"] == d["matrix"]
    for seq in (tail[3:], ("ikram", "ettiğimiz", *tail[2:]), ("ikram", ",", *tail[1:])):
        assert project(right=seq)["relative"] is None
    assert project(word="kayaya")["relative"] is None
    assert project(right=(*tail[:4], "baktı", "."))["matrix"] is None
    assert project(right=(*tail[:2], "çayın", ".", *tail[3:]))["matrix"] is None
    assert project(reader=lambda w: [] if w == "baktık" else readings(w))["matrix"] is None
    assert project(reader=lambda w: [] if w == "ettiği" else readings(w))["relative"] is None
    for paths, complete in (({}, True), ({key:[[10,20],[11,21]]}, True), (proper, False)):
        x = project(paths=paths, complete=complete)
        assert x["current"] == pilot.ABSTAIN and x["relative"] == d["relative"]
    def focus(gold_ids):
        with (patch.object(pilot.p215, "known_index", return_value=({}, set(), set())),
              patch.object(pilot.p215, "inventory", side_effect=[(proper, True), (gold_ids, True)])):
            return pilot.details(row, witness, None, readings)
    f = focus(proper)
    assert f["relative_ok"] and f["matrix_ok"] and f["witness_ok"] and f["exact"]
    assert not focus({key:[[11,21]]})["exact"]
    saved = dict(**row, group="P215", word="kayanın", proper=proper, selected_ids={},
                 decision=dict(current=pilot.ABSTAIN, predicate=None))
    counts, safe = pilot.regression([saved], {}, {}, witness, readings, io.StringIO())
    assert counts["new_name_links"] == 1 and counts["P215_unchanged"] == 0 and not safe
