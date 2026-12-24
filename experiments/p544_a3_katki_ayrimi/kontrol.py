"""Başlatıcıya ait küçük denetimler. Koşu öncesi model kullanmaz."""
from .hazirla import require,design,read,HERE
from .katki import kind,raw_scores,margin,choice,nll,MODES
from .ozet import summary,visible

def checks():
    import numpy as np
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    a=np.array([2,1],dtype=np.float32)
    b=np.array([3,2,-0.5,1.5,0.25],dtype=np.float32)
    d=np.concatenate((a,b[2:]))
    keys=("x","y")
    ids=[[2],[3,4]]
    first=raw_scores([0],ids[0],a,b,d)
    second=raw_scores([1],ids[1],a,b,d)
    check("Ortak sütunlar",first[:2]==(2,3) and second[:2]==(1,2))
    check("Ek sütunlar",first[2:]==(2.5,1.5) and second[2:]==(3.75,2.75))
    check("Özellik yok",raw_scores([0],[],a,b,d)==(2,3,3,2))
    scores={k:[v,w] for k,v,w in zip(MODES,first,second,strict=True)}
    wins={k:choice(keys,v) for k,v in scores.items()}
    check("Dört karar",wins==dict(A=0,C=0,B=1,D=1))
    parts={2:"local",3:"left",4:"right"}
    info=margin(scores,wins,ids,parts,b)
    check("Yön",info["rival"]==1 and info["ref"]==0)
    check("Ortak marj",info["shared"]==0)
    check("Ek marj",info["extra"]==2.25 and info["rounding"]==0)
    check("Üç bileşen",info["parts"]==dict(local=0.5,left=1.5,right=0.25))
    same={k:[3.0,2.0,1.0] for k in MODES}
    fixed=margin(same,dict.fromkeys(MODES,0),[[],[],[]],{},b)
    check("Sabit rakip",fixed["rival"]==1 and fixed["ref"]==0 and fixed["extra"]==0)
    check("Sıralı eşit puan",choice(keys,(1,1))==0)
    check("Ters eşit puan",choice(keys[::-1],(1,1))==1)
    check("Taşmasız kayıp",0<nll([900.,901.],1)<1)
    check("Sabit",kind(1,1,1)=="sabit")
    check("İptal",kind(0,1,0)=="dengelendi")
    check("Değişen ortak",kind(0,1,1)=="ortak adımda")
    check("Değişen ek",kind(0,0,1)=="ek adımda")
    check("Üç yol",kind(0,1,2)=="iki adımda")
    ex=[dict(wins=wins,target=1,document="d",loss=dict(A=2,C=2,B=1,D=1))]
    stats=summary("x",ex,"C","B")
    check("Kazanım",stats["gain"]==stats["net"]==stats["changed"]==1 and stats["lost"]==0)
    check("Kayıp",summary("x",ex,"B","C")["net"]==-1)
    check("Boş kapsam",summary("x",[],"A","B")["nll_after"] is None)
    check("Metin hücresi",visible("- x")=="'- x" and visible("düz")== "düz")
    check("P543 rol planı",design()==read(HERE/"plan.json"))
    return passed
