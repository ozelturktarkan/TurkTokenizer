"""Başlatıcının deney öncesi çalıştıracağı küçük yapay kontroller."""
from .hazirla import pack,require,read,HERE,design,manifest
from .tarama import documents,number,snapshot
from .incele import cell,classify,group_counts,outcome,prefix


def checks(raw,refs):
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root="yaz",pos="NOUN",tags=(),end="NOUN"):
        return pack([root,pos,[[s,"-"] for s in tags],end])
    base=key()
    same=key(tags=("CASE_ACC",))
    final=key(tags=("CASE_ACC",),end="ADJ")
    other=key(root="gün")
    pos=key(pos="VERB")
    first=dict(key=base,ids=[[5],[6]],score=2.0)
    alt=dict(key=same,ids=[[5,8]],score=1.5)
    pool=[first,alt]
    def trial(wanted,ids=None,rows=pool,complete=True):
        return classify(rows,complete,wanted,ids,[5])
    check("Anahtar boşlukları",pack('[ "yaz", "NOUN", [], "NOUN" ]')==base)
    check("Aynı anahtar",prefix(base,base)==4)
    check("Kök farkı",trial(other)==("absent",None,"lemma"))
    check("Tür farkı",trial(pos)==("absent",None,"pos"))
    check("Ek zinciri",trial(same,rows=[first])==("absent",None,"chain"))
    check("Son tür",trial(final)==("absent",None,"final"))
    check("Boş aday",trial(base,rows=[])[0]=="absent")
    check("Arama eksik",trial(other,complete=False)[0]=="incomplete")
    check("Tam olmayan aramada varlık",trial(base,complete=False)[0]=="incomplete")
    check("DEV eşleşmesi",trial(base)==("ok",1,"same"))
    check("Web tam kimlik",trial(base,[5])==("ok",1,"same"))
    check("Aynı anahtar başka fiziksel yol",trial(base,[6])==("realization",1,"ids"))
    check("Gerekli kimlik yok",trial(base,[7])==("missing_ids",1,"ids"))
    check("Kodlanamayan yol",trial(same,rows=[first,dict(alt,ids=[])])==("unencodable",2,"ids"))
    check("A3 sırası",trial(same,[5,8])==("choice",2,"chain"))
    check("Eksik kimlik sıralamadan önce",trial(same,[5,9])[0]=="missing_ids")
    check("Aynı fiziksel kimlik, farklı işlev",trial(same,[5],rows=[first,dict(alt,ids=[[5]])])[0]=="choice")
    check("Hücre koruması",cell("-den")=="'-den" and cell(None)=="" and cell([4,5])=="[4,5]")
    check("Boş puan",number(None) is None)
    invalid=False
    try:
        number(float("nan"))
    except ValueError:
        invalid=True
    check("Sonlu olmayan puan",invalid)
    bpe=dict(proposal=None,admission=None,accepted_path=None,route="BPE",input_ids=[4],reason="YOK")
    check("BPE yolu",snapshot(bpe)["chosen"] is None)
    invalid=False
    try:
        snapshot(dict(bpe,route="MORPH"))
    except ValueError:
        invalid=True
    check("Yolsuz kabul",invalid)
    w=dict(address="DEV/a/0:3",panel="DEV",document="a",sentence="a",text="yaz gelince",
           raw="yaz",start=0,end=3)
    p=dict(route="BPE",chosen=base,reason="risk",risk=.7,threshold=.8)
    q=dict(route="MORPH",chosen=base,old_choice=base,witness_choice=base,reason="accept",
           candidates=pool,ids=[5],search_complete=True,physical=3,risk=.8,threshold=.8,margin=.5)
    ref=dict(group="new_mismatch",gold=same,chosen=base,ids=[5],old_choice=base,token=0,
             a1="present",reason="accept",gold_ids=None)
    t=outcome(p,q,ref,w)
    check("Kaynak farkı",t["gold_rank"]==2 and t["gold_score_gap"]==.5 and t["root_match"])
    good=outcome(p,q,dict(ref,gold=base,group="new_match"),w)
    check("Korunan kabul",good["status"]=="ok" and not good["choice_changed"])
    check("Kanal sayımı",all(v["controls"]==v["mismatches"]==1 for v in group_counts([t,good])))
    web=outcome(p,q,dict(ref,gold=base,gold_ids=[6],root_id=6,root_key=["yaz","NOUN"],root_state="wrong"),
                dict(w,panel="P225"))
    check("Kök kimliği",not web["root_match"] and web["status"]=="realization")
    invalid=False
    try:
        outcome(p,q,dict(ref,group="new_match"),w)
    except ValueError:
        invalid=True
    check("Koruma kaybı deneyi durdurur",invalid)
    check("Ham konumlar",len(list(documents(raw)))==422 and manifest(raw)==read(HERE/"konumlar.json"))
    check("Panel kilidi",design(raw,refs)==read(HERE/"plan.json"))
    return passed
