from collections import Counter

from experiments.p198_input_lm.data import read
from .material import BASE, SIZE
from .reference import events_for, groups_at
from .score import outcome, prediction


def check():
    docs, labels = read(BASE/"panel.json"),read(BASE/"reference.json")
    assert len(docs) == len({d["document"] for d in docs}) == len(labels) == SIZE
    counts = Counter()
    for d in docs:
        previous = 0
        for u in labels[d["sentence"]]:
            assert previous <= u["start"] < u["end"] and d["text"][u["start"]:u["end"]] == u["raw"]
            previous = u["end"]
            if u["full_ids"] is not None:
                assert u["key"][:2] == u["root_key"] and u["full_ids"][0] == u["root_id"]
            counts["root"] += u["root_id"] is not None
            counts["full"] += u["full_ids"] is not None
            counts["words"] += 1
    assert dict(counts) == read(BASE/"preparation.json")["coverage"]
    unit = dict(start=0,end=3,root_id=7,full_ids=[7,9],root_key=["el","NOUN"],
                key=["el","NOUN",[["CASE_ACC","-"]],"NOUN"])
    p = dict(start=0,end=3,route="MORPH",ids=[7,9],key=unit["key"])
    assert outcome(prediction([p],unit),unit,"full") == "correct"
    assert outcome(dict(p,ids=[7,10]),unit,"root") == "correct"
    assert outcome(dict(p,ids=[7,10]),unit,"full") == "wrong"
    assert outcome(dict(p,key=["el","NOUN",[],"NOUN"]),unit,"full") == "wrong"
    assert outcome({"route":"BPE"},unit,"full") == "bpe"
    assert outcome(p,dict(unit,full_ids=None),"full") == "unresolved"
    assert outcome(prediction([dict(p,end=2),dict(start=2,end=3,route="BPE")],unit),unit,"full") == "wrong"
    token = ["1","eli","el","NOUN","NN","PersonNumber=A3sg|Possessive=Pnon|Case=Acc|Proper=False","0","root","_","_"]
    assert events_for(token,True,"NOUN")[1] == [["CASE_ACC","-"]]
    assert (0,3) in groups_at("eli",[token]) and not groups_at("tel",[token])
