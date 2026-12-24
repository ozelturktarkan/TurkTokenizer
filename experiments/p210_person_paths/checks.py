"""Preparation checks use fabricated sentences and candidate keys only."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.p208_context_signals.signals import view, vote
from .pilot import measure, physical
from .report import render
from .rules import ACC, GEN, P2, P3, narrow, shortest


def key(*events, lemma="taş"):
    return json.dumps([lemma,"PROPN",[[e,"-"] for e in events],"PROPN"],ensure_ascii=False)


def check():
    acc, poss, gen, poss_gen = (key(ACC), key(P3), key(GEN), key(P2, GEN))
    clue = [{"anchor":"Akif","basis":"ad sözlüğü"}]
    def run(left,right,keys,person=True):
        combined = vote(keys,clue)
        return narrow(combined if person else vote(),combined,tuple(left.split()),tuple(right.split()),morph)[0]
    known = {"seçti":[("seç","VERB","VERB",("TAM_PAST",))],
             "seçildi":[("seç","VERB","VERB",("VOICE_PASS","TAM_PAST"))],
             "seçen":[("seç","VERB","ADJ",("PART_AN",))],
             "beğendiği":[("beğen","VERB","ADJ",("PART_DIK",P3))],
             "eserini":[("eser","NOUN","NOUN",(P3,ACC))],
             "yeni":[("yeni","ADJ","ADJ",())]}
    def morph(token):
        return known.get(token, ())
    pair = [acc,poss]
    assert shortest(pair) == pair and shortest([poss_gen,gen]) == [gen]
    assert run("göreve Akif","seçti .",pair) == [acc]
    assert run("göreve de beğendiği Akif","seçti .",pair) == [acc]
    assert run("göreve Akif","seçildi .",pair) == pair
    assert run("göreve Akif","seçen adayı",pair) == pair
    assert run("göreve Akif","seçti denilen kişi",pair) == pair
    assert run("göreve Akif","ve sonra seçti",pair) == pair
    assert run("göreve başka birini Akif","seçti",pair) == pair
    assert run("göreve ama Akif","seçti",pair) == pair
    assert run("Akif","seçti .",pair) == pair
    assert run("göreve Akif","seçti .",pair,False) == pair
    assert run("göreve Akif","seçti .",[acc,key(P3,lemma="taşa")]) == [acc,key(P3,lemma="taşa")]
    gr = [gen,poss_gen]
    assert run("Akif","yeni eserini",gr) == [gen]
    assert run("Senin Akif","yeni eserini",gr) == gr
    assert run("Akif","ve eserini",gr) == gr
    assert run("Akif","geldi",gr) == gr
    assert not physical([acc],acc,{"proper":{acc:[[11,22],[33,22]]}})
    def row(sid, text, raw, word, gold, prior):
        start = text.index(raw)
        return dict(document="doc",id=sid,token=2,text=text,start=start,end=start+len(raw),input=word,
                    reference=gold,arms={"P209":prior,"combined_after":prior})
    prior = vote(pair,clue)
    rows = [row("a","göreve Akif Taş'ı seçti","Taş'ı","taşı",acc,prior),
            row("b","haber taşı bulundu","taşı","taşı",acc.replace("PROPN","NOUN"),vote())]
    first = rows[0]
    assert view(first["text"],first["start"],first["end"],"taşı") == (
        ("göreve","Akif"),("seçti",))
    assert view("göreve Akif taşı seçti",first["start"],first["start"]+4,"taşı") == (
        ("göreve","Akif"),("seçti",))
    pools = {"taşı":{"inventory":{"proper":{acc:[[11,22]],poss:[[11,23]]},"noun":[rows[1]["reference"]]}}}
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        result = measure(rows,pools,morph,out)
        assert result["counts"]["people_physical_after"] == 1 and result["counts"]["untouched"] == 1
        assert result["oracle"]["tied"] == 1 and not result["counts"]["lost_reference"]
        audit = list(map(json.loads,(out/"decisions.jsonl").read_text("utf8").splitlines()))
        assert audit[0]["after"] == [acc] and audit[1]["after"] == []
        assert "CASE_ACC" in render(dict(**result, success=False))
