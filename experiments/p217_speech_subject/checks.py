"""Exercise the three arms on invented text, with no production inference."""
import io
import json

from . import pilot
from .speech import decide


def check():
    none = pilot.names.ABSTAIN
    w = dict(document="D", first="ece", surname="çetin")
    pred = dict(root="konuş", root_pos="VERB", final_pos="VERB",
                events=[["TAM_PAST","-"],["AGR_3_SING","-"]])
    key = json.dumps(["kaya","PROPN",[],"PROPN"], separators=(",",":"))
    marked = json.dumps(["kaya","PROPN",[["CASE_DAT","-"]],"PROPN"])
    proper = {key:[[42]]}
    left = ("Bunu", "ifade", "eden", "Ece")
    right = (",", "şöyle", "konuştu", ":", ".")
    def arm(l=left, r=right, donor=w, paths=proper, complete=True, previous=none, gap=True, verbs=(pred,)):
        return decide(previous, "kaya", l, r, "T", donor, lambda _: (paths, complete),
                      lambda _: verbs, allow_gap=gap)
    assert arm()["current"] == ["PROPN",[key]] and arm()["speaker"]["offset"] == 2
    assert arm(gap=False)["speaker"] is None
    assert arm(l=("Ece",), r=("konuştu","."), gap=False)["speaker"]["offset"] == 0
    for donor in (None, dict(w,document="T"), dict(w,first="başka"), dict(w,surname="kaya")):
        assert arm(donor=donor)["speaker"] is None
    for r in ((",", "şöyle", "konuştuk", "."), (",", "başkan", "şöyle", "konuştu", "."),
              (",", "şöyle", "konuştu", "diyen"), ("ile", "şöyle", "konuştu", ".")):
        assert arm(r=r)["speaker"] is None
    assert arm(l=("Dinleyici", "olarak", "Ece"))["speaker"] is None
    assert arm(verbs=())["speaker"] is None and arm(paths={marked:[[42,11]]})["speaker"] is None
    for paths, complete in (({},True), ({key:[[42],[71]]},True), (proper,False)):
        res = arm(paths=paths, complete=complete)
        assert res["speaker"] and res["current"] == none
    assert arm(previous=["NOUN",["saved"]])["current"] == ["NOUN",["saved"]]
    row = dict(text="Ece Kaya, şöyle konuştu.", document="T", sentence="S", start=4, end=8,
               reference=key, predicate="konuştu", offset=2)
    def score(anchor):
        return pilot.evaluate(row, w, lambda _: (proper, True), lambda _: [pred], lambda _: (anchor, True))
    f = score(proper)
    assert f["correct_actor"] and f["exact"] and f["paired_controls"]
    assert not score({key:[[43]]})["exact"] and not score({})["exact"]
    saved = dict(**row, group="P215", token=None, word="kaya", decision=dict(current=none),
                 legacy_actor=None, ids={})
    counts, safe = pilot.regression([saved], {("S",None):saved}, w, lambda _: (proper,True),
                                    lambda _: [pred], io.StringIO())
    assert counts["new_links"] == 1 and counts["P215_unchanged"] == 0 and not safe
    from .report import render
    assert "Önceki kazanım" in render(dict(focus=f, counts=counts, witness=dict(phrase="avukat Ece Çetin",
                                           sentence="D1"), role_success=True, full_success=False))
