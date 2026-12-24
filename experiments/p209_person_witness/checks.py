"""Only synthetic examples are scored by --check."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json

from . import evidence
from .pilot import measure
from .report import render
from experiments.p208_context_signals.signals import merged, vote


def ud(i, form, lemma, pos, head, rel):
    return [str(i), form, lemma, pos, "_", "_", str(head), rel, "_", "_"]


def check():
    name = "Akif"
    word = "taşa"
    k = json.dumps(["taş","PROPN",[["CASE_DAT","-"]],"PROPN"],ensure_ascii=False)
    n = k.replace("PROPN","NOUN")
    pool = {word:{"inventory":{"proper":{k:[[101,202]]}, "noun":[n]}}}
    active = vote([k],[dict(anchor=name,basis="ad sözlüğü")],"bitişik kişi adı")
    none = vote()
    def row(doc, sid, text, raw, ref, prior):
        start = text.index(raw)
        return dict(document=doc,id=sid,token=2,text=text,start=start,end=start+len(raw),input=word,
                    reference=ref,decisions=dict(person=prior,coordination=none,combined=merged(prior,none)))

    rows = [row("D","one","Albay Akif Taş’a geldi","Taş’a",k,active),
            row("E","two","Akif taşa baktı","taşa",n,active),
            row("D","three","Uyandı, taşa baktı","taşa",n,none)]
    def sent(doc, text):
        return dict(document=doc,id=doc+"-src",tokens=[dict(raw=s) for s in text.split()])
    source = [sent("D","Albay Akif Taş’a geldi"),sent("E","Akif taşa baktı"),sent("E","ortak haber metni")]
    tagged = [ud(1,"Öğretmen","öğretmen","NOUN",2,"nmod"), ud(2,name,name,"PROPN",4,"nsubj"),
              ud(3,"Güler","Güler","PROPN",2,"flat"),ud(4,"geldi","gel","VERB",0,"root")]
    assert list(evidence.ud_mentions(tagged)) == [("akif","öğretmen","Öğretmen Akif Güler")]
    detached = [tagged[0][:6] + ["4"] + tagged[0][7:], *tagged[1:]]
    assert not list(evidence.ud_mentions(detached))
    def labelled(raw, tag):
        return dict(raw=raw,gold=tag,original_gold=tag,quality_status="ORIGINAL")
    group = [labelled("Doktor","doktor+Noun+A3sg+Pnon+Nom"),
             labelled("Akif","Akif+Noun+Prop+A3sg+Pnon+Nom"),
             labelled("Güler","Güler+Noun+Prop+A3sg+Pnon+Nom")]
    assert list(evidence.trmor_mentions(group)) == [("akif","doktor","Doktor Akif Güler")]
    group[-1]["quality_status"] = "REPAIRED"
    assert not list(evidence.trmor_mentions(group))
    ud_source = [("A",{"sent_id":"w","text":"Öğretmen Akif Güler geldi"},tagged),
                 ("A",{"sent_id":"dup","text":"ORTAK HABER METNİ."},[]),
                 (None,{"sent_id":"anon","text":"Öğretmen Akif Güler de konuştu."},tagged)]
    plan = dict(fit_documents=[],threshold_documents=[],dev_documents=[],context_by_id={})
    with patch.object(evidence,"records",side_effect=lambda _:iter(source)), \
         patch.object(evidence,"UD",[Path("fixture/only-train")]), \
         patch.object(evidence,"blocks",side_effect=lambda _:iter(ud_source)):
        bank, overlap = evidence.collect(rows, plan, lambda _:None)
    assert overlap["fixture:A"] == {"E"}
    with TemporaryDirectory() as temp:
        out = Path(temp)
        data = measure(rows,pool,bank,overlap,out)
        a,b,c = [json.loads(s) for s in (out/"decisions.jsonl").read_text("utf8").splitlines()]
        assert a["evidence"]["local"] and a["evidence"]["other_document"]
        assert a["arms"]["P209"] == active
        assert b["arms"]["P209"]["stance"] == "abstain" and b["arms"]["including_unassigned"] == active
        assert c["arms"]["P209"] == none and data["checks"]["controls_preserved"] == 1
        assert "öğretmen" in render(data).lower()
    entry = dict(corpus="trmor",document="E",group="trmor:E",sentence="w",role="doktor",phrase="örnek")
    for source_text,raw in [("Akif taşa baktı","taşa"),("Akif Taş’a baktı","Taş’a")]:
        start = source_text.index(raw)
        assert evidence.witnesses(source_text,start,start+len(raw),word,"E",active,{"akif":[entry]}, {}) == ([],[],[])
    unrelated = "Albay ayrıldı, Akif taşa baktı"
    start = unrelated.index("taşa")
    assert not any(evidence.witnesses(unrelated,start,start+4,word,"E",active,{},{}))
