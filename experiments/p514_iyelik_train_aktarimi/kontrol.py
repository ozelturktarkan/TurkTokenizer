"""Yalnız BASLAT.cmd koşusunda çalışan yapay denetimler."""
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p513_iyelik_bag_kaniti.bag import combine
from .bag import PERSONS,SECOND,THIRD,singular,paired,scope,view,infer
from .olcum import matrix,support,risk
from .hazirla import require
from .rapor import rate


def tests():
    checks=[]
    def check(name,ok):
        require(ok and name not in checks,name)
        checks.append(name)
    def make(*events,root="ev",pos="NOUN",end="NOUN"):
        return key([root,pos,[(m,"-") for m in events],end])
    dat,acc,gen="CASE_DAT","CASE_ACC","CASE_GEN"
    a,b=[make(p,dat) for p in PERSONS]
    keys=[a,b]
    ps=[(a,b)]
    check("İkinci tekil",singular(a)==SECOND)
    check("Üçüncü tekil",singular(b)==THIRD)
    check("Kişi uyumu ayrı",not singular(make("TAM_PAST","AGR_2_SING",pos="VERB",end="VERB")))
    check("Çoğul sahip ayrı",not singular(make("POSS_2_PLUR",dat)))
    check("Birinci tekil ayrı",not singular(make("POSS_1_SING",dat)))
    check("Birden çok iyelik",not singular(make(THIRD,SECOND,dat)))
    check("Etiketsiz",not singular(None))
    check("Eş çift",paired(keys)==ps)
    check("Sıra bağımsız",paired([b,a,a])==ps)
    check("Tek aday",not paired([a]))
    check("Ayrı kök",not paired([a,make(THIRD,dat,root="evim")]))
    check("Ayrı başlangıç",not paired([a,make(THIRD,dat,pos="ADJ")]))
    check("Ayrı son",not paired([a,make(THIRD,dat,end="ADV")]))
    check("Ayrı hâl",not paired([a,make(THIRD,acc)]))
    check("Ayrı ara tür",not paired([a,key(["ev","NOUN",[[THIRD,"NOUN"],[dat,"-"]],"NOUN"])]))
    check("Olay sırası",not paired([a,make(dat,THIRD)]))
    check("Ayrı çoğulluk",not paired([a,make("NUMBER_PL",THIRD,dat)]))
    check("Kökten doğrudan",scope(a)=="doğrudan" and view(a)==a)
    plural=[make("NUMBER_PL",p,dat) for p in PERSONS]
    check("Çoğul ad",scope(plural[0])=="çoğul" and paired(plural)==[tuple(plural)])
    derived=[make("A_NESS",p,dat,pos="ADJ") for p in PERSONS]
    check("Ön zincir",scope(derived[1])=="diğer zincir" and paired(derived)==[tuple(derived)])
    check("Görünüm tam yolun yerini alamaz",view(derived[0])==a and not paired([derived[0],b]))
    check("Dış hâl gerekli",not scope(make(SECOND)))
    check("Son tür ad",not scope(make(THIRD,dat,end="ADJ")))
    check("Sonraki ki",not scope(make(SECOND,"CASE_LOC","REL_KI_ADJ",end="ADJ")))
    check("İki kök karışmaz",len(paired(keys+[make(p,dat,root="yer") for p in PERSONS]))==2)
    check("Tam kaynak",support("multiple",a,ps,ps)=="eş çift")
    check("Tek kişi yolu",support("unique",a,[],[])=="çift yok")
    check("Başka tam yol",support("multiple",derived[0],ps,ps)=="başka yol")
    check("Kaynak yolu eksik",support("path_gap",a,[],[])=="kaynak yolu eksik")
    check("Desteklenmeyen etiket",support("unsupported",a,ps,ps)=="sınır veya etiket")
    check("Çift zinciri sınırlı",support("multiple",a,[],ps)=="zincir kapsam dışı")
    def sample(left,more=(),tail=(),extra=(),target=keys):
        words=[left,"evine",*tail]
        lex={left:more,"evine":list(target)+list(extra),"doğru":[make(pos="ADP",end="ADP")],
             "geldi":[make("TAM_PAST","AGR_3_SING",pos="VERB",end="VERB")]}
        return infer(words,1,paired(target),lex)
    check("Senin",sample("senin")["person"]==SECOND)
    check("Onun",sample("onun")["person"]==THIRD)
    check("Sizin",not sample("sizin")["person"])
    check("Kendi",not sample("kendi")["person"])
    check("Çoğulda ikinci kişi",sample("senin",target=plural)["person"]==SECOND)
    check("İlk sözcük",not infer(["evine"],0,ps,{"evine":keys})["person"])
    amb=[make(gen),make(SECOND)]
    tail=["doğru","geldi"]
    added=sample("komşunun",amb,tail)
    check("Eski kural erteliyor",not added["previous"] and added["proximity"]==THIRD)
    check("Yeni bağlam ekleniyor",added["signal"]==added["person"]==THIRD and added["source"]=="ek bağlam")
    check("Yüklem eksik",not sample("komşunun",amb,tail[:1])["signal"])
    check("Zarf rakibi",not sample("komşunun",amb,tail,[make(pos="ADV",end="ADV")])["signal"])
    check("Zamir üstün",sample("senin",amb,tail)["person"]==SECOND and not sample("senin",amb,tail)["signal"])
    clash=combine(dict(person=SECOND),dict(signal=THIRD))
    check("İkinci tekil korunur",clash["conflict"] and clash["person"]==SECOND)
    check("Üçüncü tekil korunur",combine(dict(person=THIRD),dict(signal=""))["source"]=="P512")
    example=[dict(reference=w,person=p) for w,p in
             [(SECOND,SECOND),(SECOND,THIRD),(SECOND,""),(THIRD,SECOND),(THIRD,THIRD)]]
    m=matrix(example,"person")
    check("İkinci tekil paydası",m[SECOND]["n"]==3 and m[SECOND]["decided"]==2)
    check("İkinci tekil ertelemesi",m[SECOND]["abstain"]==1)
    check("İkinci tekilden üçüncüye",m[SECOND]["wrong"]==m[SECOND]["third"]==sum(map(risk,example))==1)
    check("Üçüncü tekilden ikinciye",m[THIRD]["wrong"]==m[THIRD]["second"]==1)
    check("Tek taraflı grup",matrix(example[:3],"person")[THIRD]["n"]==0)
    check("Boş payda",rate(0,0)=="—")
    check("Oran",rate(1,4)=="%25,00")
    return checks
