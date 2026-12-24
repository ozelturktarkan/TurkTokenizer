"""Yalnız kullanıcı koşusunda çalışır."""
import json
from .hazirla import require
from .bag import split,decide,opinion,family,NOM,CAUS,PASS,ORDER,IMP
from .tanik import outside,groups
from .olcum import source_state,difference


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,*steps,pos="VERB",end="VERB"):
        return json.dumps([root,pos,[[t,"-"] for t in steps],end],ensure_ascii=False)
    def prior(branch,x,y,hint=None,proposal=None):
        return dict(branch=branch,case="",hint=hint or [],proposal=proposal or [],full=[x,y])
    def pair(p):
        return split(p["branch"],p["full"])
    def observe(p,*keys):
        x,y=family(pair(p),tuple(keys))
        return bool(x),bool(y)
    def review(p,proof):
        return decide(p,p["full"],proof)
    n=key("usta","COP_PRESENT","AGR_1_SING",pos="NOUN")
    dat=key("us","CASE_DAT","COP_PRESENT","AGR_1_SING",pos="NOUN")
    nom=prior("K09.2",dat,n,[n])
    check("Yalın ad solda",pair(nom)==(NOM,n,dat))
    check("Yanlış görev",not split("K09.1",[n,dat]))
    check("Yalnız yalın",observe(nom,n)==(True,False))
    check("Yalnız yönelme",observe(nom,dat)==(False,True))
    check("İkisi de var",observe(nom,n,dat)==(True,True))
    check("Yalın ad çekimsiz",observe(nom,key("usta",pos="NOUN",end="NOUN"))==(False,False))
    a=key("başla","VOICE_CAUS","VN_MA","CASE_ABL",end="NOUN")
    b=key("başlat","VN_MA","CASE_ABL",end="NOUN")
    c=prior("K13.1",a,b)
    check("Ettirgen",pair(c)==(CAUS,a,b))
    check("Ters sıra",split("K13.1",[b,a])==pair(c))
    check("Aynı gövde değil",not split("K13.1",[a,key("al","VN_MA","CASE_ABL",end="NOUN")]))
    check("Çıplak fiil yok",observe(c,key("başla","TAM_PAST"))==(False,False))
    check("İki farklı çekim",observe(c,key("başla","VOICE_CAUS","TAM_PAST"),key("başlat","TAM_PAST"))==(True,True))
    check("Yalın emir dışarıda",observe(c,key("başlat","TAM_IMP","AGR_2_SING"))==(False,False))
    x=key("gör","VOICE_PASS","CONV_MADAN",end="ADV")
    y=key("görül","CONV_MADAN",end="ADV")
    p=prior("K13.4",y,x)
    check("Edilgen",pair(p)==(PASS,x,y))
    check("Başka çatı",observe(p,key("gör","VOICE_CAUS","TAM_PAST"))==(False,False))
    check("Uzun gövde",observe(p,key("görül","TAM_PAST"))==(False,True))
    imp=key("bak","POLARITY_NEG","TAM_IMP","AGR_2_SING")
    vn=key("bak","VN_MA",end="NOUN")
    order=prior("K10.2",vn,imp,proposal=[imp])
    check("Emir",pair(order)==(IMP,imp,vn))
    check("Emir önerisini sakla",review(order,groups())["local"]==[imp])
    check("Emir seçilmez",review(order,groups())["full"]==[vn,imp])
    one=key("gel","TAM_FUT","AGR_3_SING","COP_GENERAL")
    two=key("gel","TAM_FUT","COP_GENERAL","AGR_3_SING")
    q=prior("K16.1",two,one)
    check("Sıra çifti",pair(q)==(ORDER,one,two))
    check("Aynı kök dışarıda",observe(q,one,two)==(False,False))
    check("Başka fiil sırası",observe(q,key("git","TAM_FUT","AGR_3_SING","COP_GENERAL"))==(True,False))
    check("Başka kişi",observe(q,key("git","TAM_FUT","AGR_1_SING","COP_GENERAL"))==(False,False))
    check("Tek yol",not split("K16.1",[two]))
    samples=[("a1","a",("a",),0,"x",[a],[]),("b1","b",("b",),0,"ilk",[a],[]),
             ("c1","c",("c",),0,"iki",[a],[]),("c2","c",("d",),1,"İki",[a],[]),
             ("d1","d",("ilk",),0,"HEDEF",[a],[]),("e1","e",("tam",),0,"dört",[a],[])]
    g=outside(samples,"a",("tam",),"hedef")
    check("Belge, metin ve biçim dışlaması",[r["sid"] for r in g["left"]]==["b1","c1"])
    check("Bağımsız iki biçim",opinion(g)=="left")
    check("Tek belge yetmez",not opinion(dict(g,left=[dict(z,document="x") for z in g["left"]])))
    check("Tek yazım yetmez",not opinion(dict(g,left=[dict(z,raw="tek") for z in g["left"]])))
    check("Karşı tanık",not opinion(dict(g,right=g["left"][:1])))
    check("Ettirgen tek destek",review(c,g)["full"]==[a])
    check("Ortak biçim koruması",review(c,dict(g,both=g["left"]))["full"]==[a,b])
    check("Yerel ad ve dış çekim",review(nom,g)["full"]==[n])
    check("Özne desteği yok",review(dict(nom,hint=[]),g)["full"]==[dat,n])
    reverse=dict(g,right=g["left"],left=[])
    check("Yerel karşıtlık",review(nom,reverse)["full"]==[dat,n])
    check("Yönü ters çevir",review(p,reverse)["full"]==[y])
    check("Yol ekleme yok",review(dict(nom,full=[n]),groups())["full"]==[n])
    check("Kaynak tanımsız",source_state(None,[x],[x])=="kaynak tanımsız")
    check("Kaynak mevcut",source_state(x,[x,y],[y])=="kaynak adayı var, destek dışı")
    check("Kaynak eksik",source_state(x,[y],[y])=="kaynak adayı yok")
    check("Kaynak destekli",source_state(y,[x,y],[y])=="kaynak destekli")
    check("Etiket eksik",source_state(key("x","UNSUPPORTED:Noun"),[],[])=="kaynak etiketi desteklenmiyor")
    check("Eylem adı ve zarf-fiil",difference(x,key("gör","VOICE_PASS","VN_MA","CASE_ABL"))=="-madan ve eylem adı")
    check("Ek fiil",difference(key("x","COP_WHILE"),key("x","CONV_KEN"))=="ek fiil ve -ken")
    check("Geniş zaman",difference(key("x","CONV_KEN"),key("y","TAM_AOR","CONV_KEN"))=="geniş zaman ve -ken")
    try:
        decide(c,[a],groups())
    except ValueError:
        failed=True
    else:
        failed=False
    check("Yabancı aday reddi",failed)
    return passed
