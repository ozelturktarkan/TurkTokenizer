"""Synthetic checks only. The real diagnostic is launched by the user."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .lexicon import Lexicon
from .pilot import measure
from .report import render
from .signals import Peers, decide, merged, view, vote


def key(lemma, tag, event="CASE_DAT"):
    return json.dumps([lemma, tag, [[event, "-"]], tag], ensure_ascii=False, separators=(",", ":"))


def check():
    lex = Lexicon({"akif"}, {"akif":{"özer"}}, {"peru","şili","yeni zelanda"})
    peers = Peers(lex, lambda word: [("gümüş","NOUN")] if word == "gümüşler" else [])
    pk, nk = key("özer","PROPN"), key("özer","NOUN")
    def query(left, right, keys=(nk,pk)):
        return decide(tuple(left.split()), tuple(right.split()), keys, lex, peers)
    assert query("Akif", "")["person"]["keys"] == [pk]
    assert query("Akif diye", "")["person"]["stance"] == "abstain"
    assert query("Beklenmeyen", "")["person"]["stance"] == "abstain"
    assert query("Beklenmeyen", "")["capital"]["stance"] == "PROPN"
    assert query("", "Özer", [key("akif","PROPN"),key("akif","NOUN")])["person"]["stance"] == "PROPN"
    assert query("", "Bey")["person"]["stance"] == "PROPN"
    assert len(query("Akif", "", [pk, key("özer","PROPN","CASE_ACC"), nk])["person"]["keys"]) == 2
    assert view("Akif Özer’e geldi", 5, 11, "özere") == view("Akif özere geldi", 5, 10, "özere")
    assert view("Özer’e ve özere", 0, 6, "özere")[1] == ("ve","□")
    geo = [key("peru",tag) for tag in ("NOUN","PROPN")]
    metal = [key("bakır",tag) for tag in ("NOUN","PROPN")]
    month = [key("temmuz",tag) for tag in ("NOUN","PROPN")]
    assert query("Şili ve", "", geo)["coordination"]["stance"] == "PROPN"
    assert query("", "ya da Yeni Zelanda", geo)["coordination"]["stance"] == "PROPN"
    assert query("gümüşler ve", "", metal)["coordination"]["stance"] == "NOUN"
    assert query("Şili ,", "", geo)["coordination"]["stance"] == "abstain"
    assert query("cam , yün ,", "", metal)["coordination"]["stance"] == "NOUN"
    assert query("Şili , cam ve", "", metal)["coordination"]["stance"] == "conflict"
    assert query("Mayıs ve", "", month)["coordination"]["stance"] == "conflict"
    assert query("yabancı ve", "", geo)["coordination"]["stance"] == "abstain"
    assert query("yabancı ve", "", geo)["connector"]["stance"] == "PROPN"
    assert merged(vote([pk]),vote([nk]))["stance"] == "conflict"
    common = key("bakır","NOUN")
    proper = key("bakır","PROPN")
    pool = {"bakıra":dict(noun=[common], proper={proper:[(100,200)]})}
    rows = []
    for i, (text, raw, gold, panel) in enumerate([("Akif Bakır’a geldi","Bakır’a",proper,"controlled_proper"),
            ("gümüş ve bakıra zam geldi","bakıra",common,"natural_common")]):
        start = text.index(raw)
        rows.append(dict(document=str(i),id=str(i),token=0,input="bakıra",reference=gold,text=text,
                         panel=panel,start=start,end=start+len(raw)))
    with TemporaryDirectory() as temp:
        out = Path(temp)
        result = measure(rows, pool, lex, peers, out)
        assert result["totals"]["combined"]["single_correct"] == 2
        assert result["totals"]["combined"]["one_physical_proper_correct"] == 1
        assert result["spread"]["combined"]["macro_gap_pp"] == 100.0
        assert result["spread"]["combined"]["both_classes_correct_forms"] == 1
        assert len((out/"decisions.jsonl").read_text("utf8").splitlines()) == 2
        assert "bakıra" in json.loads((out/"by-form.json").read_text("utf8"))
        assert "1/1" in render(json.loads(json.dumps(result)))
