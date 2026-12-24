"""Başlatıcıdaki yapay karşıtlıklar ve sayaç denetimleri. Model eğitmez."""
import json
import math
import numpy as np
from scipy import sparse
from experiments.p543_kontrollu_a3.dosya import read,require
from .hazirla import HERE
from .ozellik import columns,cue,BLOCKS,DIMENSIONS
from .durdurma import update
from .egitim import losses,parameters,objective
from .olcum import choice


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    plan=read(HERE/"plan.json")
    rule=plan["stop"]
    check("52 ayrı bağlam sütunu",sum(c*n for _,_,c,n in BLOCKS)==52)
    check("P21 temel boyutu",DIMENSIONS==1048576)
    check("Kapı yok",not plan["calibration_authorized"] and not plan["gate_training"])
    check("9/3 ve beşli aralık",(rule["patience"],rule["joker_patience"],rule["validate_every"])==(9,3,5))
    def encode(events,last="NOUN",root="gel",pos="VERB"):
        return json.dumps([root,pos,[v if isinstance(v,tuple) else (v,"-") for v in events],last])
    vn=("VN_MA","NOUN")
    sing="POSS_3_SING"
    pl="POSS_3_PLUR"
    paths=(encode([vn,"NUMBER_PL",sing]),encode([vn,"NUMBER_PL",pl]),encode([vn,pl]))
    left=("Can","ve","Ece'nin","sırasıyla","10","ve","20","puan")
    def cols(keys,prefix=(),suffix=()):
        return columns(prefix+("hedef",)+suffix,len(prefix),keys)
    check("Dağıtım üçlü",cols(paths,left)==[[0],[5],[10]])
    check("Dağıtım sınırı",cols(paths,left+(",",))==[[4],[9],[14]])
    check("Tek aday",cols(paths[:1])==[[]])
    check("Yol sırası",cols(paths[::-1],left)==cols(paths,left)[::-1])
    check("Yalın tamlayan",cue(0,["onun"],None)==3)
    check("Çoğul tamlayan",cue(0,["onların"],None)==1)
    check("Eşgüdüm",cue(0,["can","ve","ece'nin"],None)==2)
    noun=encode([sing],root="el",pos="NOUN")
    acc=encode(["CASE_ACC"],root="el",pos="NOUN")
    check("İyelik ve belirtme",cols((noun,acc),("onun",))==[[15],[21]])
    check("Belirtme kök farkı",cols((noun,acc.replace('"el"','"kol"')))==[[],[]])
    check("Önceki belirleyici",cols((noun,acc),("bu",))==[[17],[23]])
    check("Sağ sınır",cols((noun,acc))==[[19],[25]])
    dik=tuple(encode([("PART_DIK",end),sing],end) for end in ("NOUN","ADJ"))
    check("Koşul sözcüğü",cols(dik,suffix=("takdirde",))==[[27],[32]])
    check("Zaman sözcüğü",cols(dik,suffix=("zaman",))==[[28],[33]])
    check("İlişki sözcüğü",cols(dik,suffix=("için",))==[[29],[34]])
    check("Kişi farkı",cols((dik[0],dik[1].replace(sing,pl)))==[[],[]])
    voice=("VOICE_PASS","VERB")
    future=(encode([voice,"TAM_FUT","AGR_3_SING"],"VERB"),
            encode([voice,("PART_FUT","ADJ")],"ADJ"),encode([voice,("PART_FUT","NOUN")]))
    check("Edilgen gelecek",cols(future,suffix=(".",))==[[37],[42],[47]])
    check("Sıfat-fiiller tek başına",cols(future[1:])==[[],[]])
    check("Edilgen bağlaç",cols(future,suffix=("ve",))==[[39],[44],[49]])
    check("Son sütun",cols(future,suffix=("örnek",))==[[41],[46],[51]])
    check("Kişi uyumsuz rakip",cols((future[0].replace("AGR_3_SING","AGR_3_PLUR"),*future[1:]))==[[],[],[]])
    check("Eşit puan",choice(["b","a"],[1.,1.])==1)
    def step(hist,macro,train=.8,worse=17):
        doc={str(i):macro if i<worse else 1. for i in range(17)}
        x=dict(iteration=5*(1+len(hist)),train=train,macro=macro,micro=macro,documents=doc)
        hist.append(update(hist,x,rule))
        return hist[-1]
    seq=[]
    check("İlk kayıt",step(seq,1.)["improved"])
    for _ in range(5): step(seq,1.)
    check("Beş sabır",seq[-1]["normal"]==5 and seq[-1]["joker"]==0)
    check("Yeni en iyi",step(seq,.98)["improved"] and seq[-1]["normal"]==seq[-1]["joker"]==0)
    check("Küçük oynama",not step(seq,.97999)["improved"])
    seq=[]
    step(seq,1.)
    for _ in range(9): step(seq,1.)
    check("Normal duruş",seq[-1]["stop"]=="sabır" and seq[-1]["normal"]==9)
    seq=[]
    step(seq,1.)
    for i in range(1,4): step(seq,1.+i*.02,.8-i*.01)
    check("Joker duruşu",seq[-1]["stop"]=="joker" and seq[-1]["joker"]==3)
    seq=[]
    step(seq,1.)
    step(seq,1.02,.7)
    check("Sekiz belge yetmez",step(seq,1.04,.6,8)["joker"]==0 and seq[-1]["normal"]==2)
    check("Öğrenme düşüşü yok",step(seq,1.06,.6)["joker"]==0)
    step(seq,1.08,.5)
    step(seq,1.10,.4)
    check("İki jokerden dönüş",step(seq,.95,.3)["joker"]==seq[-1]["normal"]==0)
    seq=[]
    step(seq,1.)
    for _ in range(6): step(seq,1.)
    for i in range(1,4): step(seq,1.+i*.02,.8-i*.01)
    check("İki neden",seq[-1]["reasons"]==["joker","sabır"])
    seq=[]
    step(seq,1.)
    check("Fark eşiğinin altı",step(seq,1.005,.7)["joker"]==0)
    check("Dokuz belge yeterli",step(seq,1.02,.6,9)["joker"]==1)
    batch=(sparse.eye(4,dtype=np.float32,format="csr"),np.array([0,2]),np.array([True,False,False,True]))
    settings,l2=parameters(plan["a3"])
    check("P560 amaç katsayıları",settings==dict(context_ce=.02,paired=0) and l2==1e-6)
    value,grad=objective(np.ones(4,dtype=np.float64),batch,batch,None,settings,l2)
    check("Yardımcı kayıp ve L2",math.isclose(value,1.02*math.log(2)+4e-6,rel_tol=1e-12))
    check("Yardımcı gradyan ve L2",np.allclose(grad,1.02*np.array([-.25,.25,.25,-.25])+2e-6,
                                             rtol=0,atol=1e-12))
    check("Eşit NLL",np.allclose(losses(batch,np.zeros(4))[0],math.log(2)))
    check("Taşmasız NLL",np.allclose(losses(batch,np.array([1000.,0.,-1000.,0.]))[0],0.))
    return passed
