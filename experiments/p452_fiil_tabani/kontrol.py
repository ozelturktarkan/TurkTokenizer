"""Sözleşme sınamaları sadece kullanıcı BASLAT.cmd çalıştırınca yapılır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require
from .bag import (project,lower,roots_for,classify,relative,allowed,independent,pairable,decide,
                  DEN,VERB,NOUN)


def tests():
    rules=Rules()
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def key(root,pos,events,end="NOUN"):
        return json.dumps([root,pos,events,end],separators=(",",":"))
    vn=["VN_MA","NOUN"]
    make=["MAKE","VERB"]
    past=["TAM_PAST","-"]
    verb=key("xla","VERB",[vn])
    noun=key("x","NOUN",[make,vn])
    name=key("x","PROPN",[make,vn])
    neg=key("xla","VERB",[["POLARITY_NEG","-"],["TAM_IMP","-"]],"VERB")
    link=dict(role="K08.2",anchor=dict(keys=["y"]))
    u=dict(role="K08.2",complete=True,keys=[verb,noun,name,neg],supported=[verb,noun,name],
           kept=[verb,noun,name,neg],links=[link])
    def call(pos="tasarim",**changes):
        return project(rules,pos,{**u,**changes})
    t=call()
    both=t["branches"]
    check("İki hipotez ayrı",both=={VERB:[verb],DEN:[noun]})
    check("Özel ad korunur",t["other"]==[name] and t["kept"]==[verb,noun,name,neg])
    check("Uygulama yok",not t["applied"])
    check("Olumsuzluk işlem adı olamaz",not any(call(supported=[neg])["branches"].values()))
    check("Tek fiil adayı",call(supported=[verb])["branches"]=={DEN:[],VERB:[verb]})
    check("Tek türetim adayı",call(supported=[noun])["branches"]=={DEN:[noun],VERB:[]})
    check("Eksik arama",not call(complete=False)["active"])
    check("Aday yok",not call(supported=[])["active"])
    check("Bağ yok",not call(links=[])["active"])
    check("Uyumsuz dayanak",not call(role="object")["active"])
    check("Ertelenen",not call(role="defer")["active"])
    check("Bağlı emir",not call(role="K08.3",links=[dict(link,role="K08.3")])["active"])
    check("Ayrı 55 kontrol",len(rules.controls)==55 and all(not call(pos=p)["active"] for p in rules.controls))
    left=dict(key=noun,base="xla",outer=[["id","VN_MA","ma"]])
    right=dict(left,key=verb)
    check("Aynı dış ek",pairable(both,[left,right]))
    check("Başka ek kaydı",not pairable(both,[left,dict(right,outer=[["id2","VN_MA","ma"]])]))
    check("Taban farkı",not pairable(both,[left,dict(right,base="xa")]))
    roots=roots_for(both)
    v=key("xla","VERB",[past],"VERB")
    n=key("x","NOUN",[make,past],"VERB")
    bare=key("x","NOUN",[])
    check("Çift tanık oy vermez",classify([v,n],roots)["shared"] and not classify([v,n],roots)["exclusive"])
    check("İlgisiz okuma",not classify([v,key("z","NOUN",[])],roots)["exclusive"])
    check("Doğrudan tanık",classify([v],roots)["exclusive"]["side"]==VERB)
    check("Türetim tanığı",classify([n],roots)["exclusive"]["side"]==DEN)
    check("Ad bağımsızdır",relative(bare,roots)["side"]==NOUN)
    check("Adlaşma tekrarı",all(relative(k,roots) is None for k in (noun,verb,name)))
    r=dict(role="ranker_fit",eligible=True,complete=True,word=True,alignment="exact",address="a",
           raw="İZ",signature="s",document="d")
    check("Türkçe harf",lower("Iİ")=="ıi")
    check("Ayrı yazım",allowed(r,set(),{"x"}))
    check("Aynı yazım",not allowed(r,set(),{"iz"}))
    check("Ayrı adres",not allowed(r,{"a"},set()))
    check("Değerlendirme dışarıda",not allowed(dict(r,role="assessment"),set(),set()))
    check("Aynı belge",not independent(r,"d","s2"))
    check("Aynı imza",not independent(r,"d2","s"))
    check("Başka belge ve içerik",independent(r,"d2","s2"))
    def vote(side,i):
        return dict(side=side,raw="w"+str(i),chain="e"+str(i),doc=str(i),signature="s"+str(i))
    a,b=vote(VERB,1),vote(VERB,2)
    c,d=vote(DEN,1),vote(DEN,2)
    extra=vote(NOUN,3)
    def choice(*votes):
        return decide(both,True,votes)
    check("Tanık yok",choice()["reason"]=="ayirici_yok")
    check("Ad tek başına yetmez",choice(extra)["branch"] is None)
    check("Tekrarlı biçim",choice(a,a,a)["reason"]=="az_tanik")
    check("Tek belge",choice(a,dict(b,doc=a["doc"]))["branch"] is None)
    check("Tek ek dizisi",choice(a,dict(b,chain=a["chain"]))["branch"] is None)
    check("Tek içerik",choice(a,dict(b,signature=a["signature"]))["branch"] is None)
    check("Doğrudan eğilim",choice(a,b)["key"]==verb)
    check("Ad dayanağı aranır",choice(c,d)["reason"]=="ad_tanigi_yok")
    check("Türetim eğilimi",choice(c,d,extra)["key"]==noun)
    check("Çelişkide dur",choice(a,b,c)["reason"]=="celiski")
    check("Yol eksikliği",decide({DEN:[],VERB:[verb]},False,[a,b])["branch"] is None)
    check("Dış ek farkı",decide(both,False,[a,b])["branch"] is None)
    return passed
