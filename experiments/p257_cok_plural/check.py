"""Structure checks only. This entry point never loads the inference router."""
import json

from .audit import annotate, classify, paths, summarize
from .material import band, plan, verify_inputs
from .report import examples, render


def structures():
    def key(events, pos="NOUN", final="NOUN"):
        return json.dumps(["k",pos,events,final])
    num = ["NUMBER_PL","-"]
    direct = key([num])
    derived = key([["A_NESS","NOUN"],num],"ADJ")
    extended = key([num,["CASE_DAT","-"]])
    assert classify(direct) == "direct" and classify(derived) == "derived"
    assert classify(extended) == "extended" and classify(key([])) == "none"
    assert classify(key([["POSS_3_PLUR","-"]])) == "none"
    assert classify(key([["AGR_3_PLUR","-"]],"VERB","VERB")) == "none"
    assert classify(key([num],"PROPN","PROPN")) == "other_pos"
    assert classify(key([["CASE_DAT","-"],num])) == "other_final"
    assert band(0.9,None) == "no_threshold" and band(0.5,0.5) == "pass" and band(0.4,0.5) == "below"
    n = dict(p185_key=direct,p249_key=direct,pos="NOUN",state="agree",right_unit=2,right_start=4)
    assert paths(dict(n,p249_key=derived)) == (None,"conflict")
    assert paths(dict(n,p249_key=None,state="missing",pos=None)) == (None,"missing")
    r = dict(id="fixture", document="A", fold=0, signature="sample", text="çok kler",
             raw="çok", right="kler", right_unit=2, right_start=4, right_aligned=True,
             right_source="k+Noun+A3pl+Pnon+Nom", start=0, unit=0, family="fixture",
             band="below", gold_key=key([],"DET","DET"), status="wrong")
    row = annotate(r,dict(neighbor=n,shared_pair=True))
    assert row["right_gold_kind"] == "direct" and row["review_plural"]
    data = summarize([row])
    assert data["bands"]["below"]["kinds"]["direct"]["shared"]["non_adv_docs"] == 1
    assert data["bands"]["pass"]["total"]["shared"]["rows"] == 0
    assert "fixture" in examples([row]) and "DET" not in examples([row])
    for summary in (data,summarize([])):
        assert "COGUL.md" in render(dict(summary,archive_rows=0,new_texts=1,new_locations=1))


def preflight():
    verify_inputs()
    structures()
    rows, cache, requests = plan()
    assert (len(rows),len(cache),len(requests),sum(len(t["rows"]) for t in requests)) == (1385,661,673,698)
    assert all(set(t) == {"text","rows"} and set(req) == {"unit","raw","start","end","family","right"}
               and (t["text"],req["unit"]) not in cache for t in requests for req in t["rows"])
    print("P257 hazırlığı doğrulandı. 1.385 TRAIN konumu, arşivde 674 kayıt, "
          "673 metinde 698 yeni konum. Model yüklenmedi, deney başlatılmadı.")
