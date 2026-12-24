"""Yapay yapılar ve ayrımlar. Eğitim veya kalibrasyon yok."""
from .hazirla import require
from .kanit import (Index,lower,surface,novelty,registry,context_words,overlaps,record,stats)


def tests():
    checks=[]
    def test(title,ok):
        require(ok,title)
        checks.append(title)
    test("Türkçe I",lower("ISIRIK")=="ısırık" and lower("İZ")=="iz")
    test("NFC",lower("I\u0307Z")=="iz")
    for raw,v in [("Ev","exact"),("EV","folded"),("Arı","unit"),("Gül","authored"),("Kök","new")]:
        test("yüzey "+v,surface(raw,{"Ev"},{"ev"},{"arı"},{"gül"})==v)
    src = Index()
    x = '["ev","NOUN",[],"NOUN"]'
    y = '["ev","NOUN",[["CASE_ACC","-"]],"NOUN"]'
    z = '["gül","NOUN",[["CASE_ACC","-"]],"NOUN"]'
    a = '["gül","VERB",[],"VERB"]'
    src.add(x,"ev")
    test("Yol",novelty(src.flags(x,"EV"))=="known_path")
    test("Yeni desen",novelty(src.flags(y,"evi"))=="new_pattern")
    test("Yeni kök",novelty(src.flags(z,"gülü"))=="new_root")
    src.add(z,"gülü")
    test("Kökten bağımsız desen",novelty(src.flags(y,"evi"))=="known_pattern")
    test("Aynı kök başka tür",novelty(src.flags(a,"gül"))=="new_pos")
    test("Sözlük türü",registry(a,src.lemma,src.typed)=="other_pos")
    test("Sözlük",registry(z,src.lemma,src.typed)=="typed" and registry(x,set(),set())=="missing")
    words=["a","b","?","c","d","e"]
    test("Yakın komşu",set(context_words(words,0))=={"a","b","?","c"})
    test("Uzak sınır",len(list(context_words(list(range(19)),0)))==13)
    test("Sol komşu",set(context_words(words,5))=={"e","d","c","?"})
    row=dict(role="fit",document="d",signature="s",old="o",folded="a",group=1,words=1)
    left=dict(row,role="ranker_fit",document="t",signature="b",old="h",group=0)
    _,shared,marked=overlaps([row,left,dict(left,group=-1,document="d")])
    test("Belge dışlama",not shared["fit+ranker_fit"]["document"] and marked=={"a"})
    row.update(address="a/0",slot=0,raw="Ev",status="multiple",gold_key=x,
               proposal_key=y,selector="different",candidates=2,fold="ev")
    testrow = record(row,dict(fold="ev"),src,src,src,(src.lemma,src.typed))
    test("Kök ayrı yol ayrı",testrow["proposal_typed"] and stats([testrow])["choice"]["different"]==1)
    bad = dict(row,status="empty",proposal_key=None,selector="absent")
    test("Eksik aday",stats([record(bad,dict(fold="ev"),src,src,src,(src.lemma,src.typed))])["present"]==0)
    return checks
