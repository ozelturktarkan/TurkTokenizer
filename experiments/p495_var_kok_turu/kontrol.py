"""Yalnız kullanıcı koşusunda yapay çiftler ve olumsuz kontroller."""
from copy import deepcopy
import json
from .hazirla import require
from .bag import pair,views


def tests():
    passed=[]
    def check(name,test):
        require(test and name not in passed,name)
        passed.append(name)
    def k(pos,root="iyi",cop="COP_PAST",agr="AGR_3_SING",end="VERB",boundary="VERB"):
        return json.dumps([root,pos,[[cop,boundary],[agr,"-"]],end])
    def cache(keys):
        paths={}
        for key in keys:
            root,pos,events,end=json.loads(key)
            tag=events[0][0]
            parts=[dict(kind="ROOT",lexeme_id=pos,root_pos=pos,surface=root),
                   dict(kind="AFFIX",record_id="R",morpheme_id=tag,surface="ydi" if tag=="COP_PAST" else "yse"),
                   dict(kind="AFFIX",record_id="A",morpheme_id=events[1][0],surface="")]
            paths[key]=[dict(key=key,parts=parts,registry_analysis=dict(lexeme_id=pos,record_ids=["R","A"],
                        morpheme_ids=[tag,events[1][0]]))]
        return dict(complete=True,paths=paths)
    a,b=k("ADJ"),k("NOUN")
    keys=[a,b]
    c=cache(keys)
    orig=deepcopy(c)
    def preserved(xs,bank):
        return all(v==xs for v in views("iyiydi",xs,bank)["modes"].values())
    result=views("iyiydi",keys,c)
    check("Çift korunur",result["modes"]["base"]==keys)
    check("Sıfat seçeneği",result["modes"]["adj"]==[a])
    check("Ad seçeneği",result["modes"]["noun"]==[b])
    check("Sıra bağımsız",views("iyiydi",[b,a],c)["modes"]["noun"]==[b])
    check("Aynı ek kayıtları",result["proof"]["equal_records"])
    check("Farklı kök kimlikleri",result["proof"]["lexemes"]=={"NOUN":["NOUN"],"ADJ":["ADJ"]})
    check("Önbellek korunur",c==orig)
    cond=[k(p,cop="COP_COND")for p in ("NOUN","ADJ")]
    check("Koşul",views("iyiyse",cond,cache(cond))["modes"]["noun"]==cond[:1])
    check("Boş",preserved([],None))
    check("Tek",preserved([b],c))
    check("Üçüncü okuma",preserved([a,b,k("VERB")],c))
    check("Fiil",pair([b,k("VERB")]) is None)
    check("Özel ad",pair([a,k("PROPN")]) is None)
    check("Aynı tür",pair([b,b]) is None)
    check("Kök ayrımı",pair([a,k("NOUN","başka")]) is None)
    check("Kip ayrımı",pair([a,cond[0]]) is None)
    check("Şimdiki zaman",pair([k(p,cop="COP_PRESENT")for p in ("NOUN","ADJ")]) is None)
    check("Kişi",pair([k(p,agr="AGR_1_SING")for p in ("NOUN","ADJ")]) is None)
    check("Son tür",pair([k(p,end="ADJ")for p in ("NOUN","ADJ")]) is None)
    check("Ek sınırı",pair([k(p,boundary="-")for p in ("NOUN","ADJ")]) is None)
    check("Eksik önbellek",preserved(keys,None))
    check("Eksik arama",preserved(keys,dict(c,complete=False)))
    check("Eksik fiziksel aday",preserved(keys,cache([a])))
    check("Yanlış yüzey",views("iyiyse",keys,c)["proof"] is None)
    d=deepcopy(c)
    path=d["paths"][a][0]
    path["registry_analysis"]["lexeme_id"]="NOUN"
    check("Bozuk sözlük kaydı",preserved(keys,d))
    path["parts"][0]["lexeme_id"]="NOUN"
    check("Çakışan kimlik",preserved(keys,d))
    d=deepcopy(c)
    path=d["paths"][b][0]
    path["parts"][1]["record_id"]="S"
    check("Bozuk ek kaydı",preserved(keys,d))
    path["registry_analysis"]["record_ids"][0]="S"
    check("Farklı fiziksel ek kaydı",views("iyiydi",keys,d)["proof"]["equal_records"] is False)
    path["parts"][1]["morpheme_id"]="COP_COND"
    check("Bozuk morfem",preserved(keys,d))
    d=deepcopy(c)
    path=d["paths"][a][0]
    path["parts"][0]["surface"]="iyiy"
    path["parts"][1]["surface"]="di"
    check("Yüzey aynı sınır farklı",preserved(keys,d))
    path["parts"]=[]
    check("Boş kayıt",preserved(keys,d))
    return passed
