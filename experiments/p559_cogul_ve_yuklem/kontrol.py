"""Küçük yapay karşıtlıklar. Deneyin başında kullanıcı çalıştırır."""
import json
from experiments.p543_kontrollu_a3.dosya import require
from .bag import SING,PLUR,decide,distribution,predicate,future,has_object


def tests():
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    left="Can ve Ece'nin sırasıyla 12 ve 20 puan".split()
    check("Dağıtım",distribution(left))
    check("Tek sayı",not distribution(left[:5]))
    check("Tek başına bağlaç",not distribution(left[:3]))
    check("İşaretsiz iki sayı",not distribution(left[:3]+left[4:]))
    check("Virgül sınırı",not distribution(left[:3]+[","]+left[3:]))
    check("İkileme",distribution("Can ve Ece'nin ayrı ayrı".split()))
    paths=[dict(key=k,plural=p,poss=o,root="gel",start="VERB",formation="yalın")
           for k,p,o in (("a",True,SING),("b",True,PLUR),("c",False,PLUR))]
    scores={"a":5.0,"b":2.0,"c":1.0}
    check("Puan ve dağıtım",decide(paths,left,scores)["pick"]=="b")
    check("Sıra bağımsız",decide(paths,[],scores)==decide(paths[::-1],[],scores))
    check("Puan ile tekil iyelik",decide(paths,[],scores)["owner"]==SING)
    check("Eşitlik",not decide(paths,[],dict.fromkeys(scores,2.0))["pick"])
    check("Tek değerli ad sayısı",decide(paths[:2],[],{})["number"] is True)
    check("İyelik ayrı",not decide(paths[:2],[],{})["owner"])
    check("İyeliksiz",decide([],[],{})["number"] is None)
    check("Çoğul eki yok",decide(paths[2:],[],{})["number"] is False)
    def key(root,tags,end):
        return json.dumps([root,"VERB",tags,end],ensure_ascii=False)
    passive=[["VOICE_PASS","VERB"]]
    fin=key("gör",passive+[["TAM_FUT","-"],["AGR_3_SING","-"]],"VERB")
    adj=key("gör",passive+[["PART_FUT","ADJ"]],"ADJ")
    check("Çatı ve kök",future([fin,adj],[fin])==[adj])
    check("Farklı kök",not future([adj.replace("gör","bil")],[fin]))
    check("Farklı türetim",not future([key("gör",[["PART_FUT","ADJ"]],"ADJ")],[fin]))
    check("Üçüncü çoğul yargı",not future([adj],[fin.replace("AGR_3_SING","AGR_3_PLUR")]))
    obj=key("oku",[["PART_FUT","NOUN"],[SING,"-"],["CASE_ACC","-"]],"NOUN")
    check("Nesne",has_object([obj]))
    check("Dış hâl",not has_object([obj.replace("CASE_ACC","CASE_LOC")]))
    base=dict(offset=0,keys=[],missing=[3],reason="Son sözcükte aday yok")
    def gap(raw="incelemekte",old=base,keys=None,complete=True,stop=".",before=obj):
        return predicate(old,[{},dict(keys=[before],complete=True),
              dict(raw=raw,keys=keys or [],complete=complete),dict(raw=stop)])
    check("Yüzeyden yer",gap()["offset"]==3)
    check("Aday eklenmedi",not gap()["primary"] and not gap()["secondary"])
    check("Kalın ünlü",gap("anlatmakta")["surface_only"]["infinitive"]=="anlatmak")
    check("Eksik arama",not gap(complete=False)["offset"])
    check("Yol varsa ertele",not gap(keys=[fin])["offset"])
    check("İç virgül",not gap(stop=",")["offset"])
    check("Başlık",not gap(old=dict(base,reason="Numaralı başlık sınırı"))["offset"])
    check("İki boşluk",not gap(old=dict(base,missing=[2,3]))["offset"])
    check("Nesne yok",not gap(before=fin)["offset"])
    check("Başka son",not gap("incelemekten")["offset"])
    return passed
