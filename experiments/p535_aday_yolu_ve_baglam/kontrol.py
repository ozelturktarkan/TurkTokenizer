"""Yapay sınamalar kullanıcı koşusunda başlatılır."""
import json
from .bag import expansion, select, decide, BASE, MODES, NEW, contextual
from .hazirla import require
from .kaynak import explain
from .olcum import state, transition
from experiments.p521_dort_dal_uyumu.bag import parse

def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def u(raw,*keys):
        return dict(raw=raw,keys=keys,joined=True,group=1,word=bool(keys),complete=bool(keys))
    def noun(raw,root,*tags):
        return u(raw,key(root,"NOUN",*tags))


    def flags(**kw):
        return dict(dict(det=False,degree=False,clear_owner=False,owner=False,finite=False,
            linker=False,left_linker=False,head=False,compound=False,full_forms=0,base_forms=0,
            next_pronoun=False,modifier=False,clause=False,through=False,becoming=False,left_gen=False,
            adjective=False,attr_head=False,predicate=False),**kw)
    def rival(base,prior,k,raw="sözcük",**kw):
        return expansion(*parse([base,prior,k]),raw,flags(**kw))
    def compare(raw,base,prior,alternatives,allowed=(),**kw):
        votes=[] if base==prior else [dict(key=prior)]
        seq=[u(raw,base,prior,*alternatives)]
        return decide(seq,0,[base],[prior],[prior],allowed,dict(votes=votes,signals=flags(**kw)),
                      None,None,({},{}))
    dat="CASE_DAT"
    acc="CASE_ACC"
    p3="POSS_3_SING"
    ness="A_NESS"
    nom=key("sessizlik","NOUN",dat)
    stem=key("sessiz","ADJ",ness,dat,end="NOUN")
    deep=key("ses","NOUN","WITHOUT",ness,dat)
    check("Temel seçim",BASE=="ek34" and len(MODES)==7 and len(NEW)==4)
    check("İki türetim",rival(nom,stem,deep,det=True,finite=True)["level"]==2)
    check("Bağ olmadan inceleme",rival(nom,stem,deep)["level"]==0)
    check("Edat engeli",rival(nom,stem,deep,det=True,finite=True,linker=True)["level"]==0)
    check("Farklı dış hâl",rival(nom,stem,key("ses","NOUN","WITHOUT",ness,acc)) is None)
    check("Farklı son tür",rival(nom,stem,key("ses","NOUN","WITHOUT",ness,dat,end="ADJ")) is None)
    check("Eksik iç ek",rival(nom,stem,key("ses","NOUN",ness,dat)) is None)
    check("Aynı kökü yeniden türetme",rival(nom,stem,key("sessiz","NOUN","WITHOUT",ness,dat)) is None)
    check("Yanlış ara tür",rival(nom,nom,deep) is None)
    check("Yol birleştirme yok",rival(nom,stem,key("ses","NOUN","WITHOUT",dat)) is None)
    check("Ek sırası",rival(nom,stem,key("ses","NOUN",ness,"WITHOUT",dat)) is None)
    check("Tamlayan olmadan yönelme",rival(nom,stem,deep,owner=True,clear_owner=True)["level"]==0)
    r=compare("sessizliğe",nom,stem,[deep],det=True,finite=True)
    check("Ortak derin yol",r["ek35"]==r["dar35"]==r["yol35"]==[deep])
    check("Ayrı bağ koşulu",r["bag35"]==[stem])
    check("Öneri sayısı",r["facts35"]["previous_count"]==2 and len(r["facts35"]["options"])==1)
    check("İzin kısıtı",compare("sessizliğe",nom,stem,[deep],[stem],det=True,finite=True)["ek35"]==[stem])
    check("Eksik aday oluşturulamaz",compare("sessizliğe",nom,stem,[],det=True,finite=True)["ek35"]==[stem])
    check("Tekrarlı aday",compare("sessizliğe",nom,stem,[deep,deep],det=True,finite=True)==r)
    cv=key("çık","VERB","VOICE_CAUS","VN_MA",dat,end="NOUN")
    nv=key("çıkarma","NOUN",dat)
    sv=key("çıkar","VERB","VN_MA",dat,end="NOUN")
    check("Ettirgen",rival(nv,sv,cv,det=True,finite=True)["level"]==1)
    check("Çatı dış çekimi",rival(nv,sv,key("çık","VERB","VOICE_CAUS","VN_MA",acc,end="NOUN")) is None)
    check("Edilgenle karıştırma",rival(nv,sv,key("çık","VERB","VOICE_PASS","VN_MA",dat,end="NOUN")) is None)
    check("Ettirgen dar seçim",compare("çıkarmaya",nv,sv,[cv],det=True,finite=True)["dar35"]==[sv])
    ca=key("karşılaş","VERB","VOICE_CAUS","VN_MA",p3,end="NOUN")
    na=key("karşılaştırma","NOUN",p3)
    sa=key("karşılaştır","VERB","VN_MA",p3,end="NOUN")
    check("Ettirgen ve iyelik",rival(na,sa,ca,clear_owner=True,owner=True)["level"]==2)
    nb=key("benzerlik","NOUN",p3)
    sb=key("benzer","ADJ",ness,p3,end="NOUN")
    cb=key("benze","VERB","PART_AOR",ness,p3,end="NOUN")
    check("Sıfat-fiil ve iyelik",rival(nb,sb,cb,clear_owner=True,owner=True)["level"]==1)
    check("Rakip tamlayan",rival(nb,sb,cb,owner=True)["level"]==0)
    abl=key("eski","NOUN","CASE_ABL")
    adv=key("eskiden","ADV")
    check("Derece ve zarf",rival(abl,abl,adv,"Eskiden",degree=True,finite=True)["level"]==2)
    check("Zarfta çıplak yazım",rival(abl,abl,adv,"eski",degree=True) is None)
    check("Zarfta derece şartı",rival(abl,abl,adv,"eskiden") is None)
    check("Tamlayanda eksiz zarf yok",rival(abl,abl,adv,"eskiden",degree=True,owner=True) is None)
    check("Eşitlikten zarfa",rival(key("ön","NOUN","CASE_EQU"),abl,key("önce","ADV"),"önce",degree=True)["level"]==1)
    ilk=key("ilk","NOUN",dat)
    ilke=key("ilke","NOUN")
    check("Nicelik başı yok",rival(ilk,ilk,ilke,"ilke",degree=True,det=True,full_forms=3)["level"]==0)
    check("Nicelik başı var",rival(ilk,ilk,ilke,"ilke",degree=True,det=True,full_forms=3,compound=True)["level"]==1)
    check("Zayıf yalın kök",rival(ilk,ilk,ilke,"ilke",degree=True,det=True,full_forms=1) is None)
    poss=key("kitap","NOUN",p3)
    obj=key("kitap","NOUN",acc)
    check("Hâl rakibi",rival(poss,poss,obj,owner=True)["group"]=="hâl")
    check("Kökü farklı belirtme",rival(poss,poss,key("defter","NOUN",acc),owner=True) is None)
    check("Belirtme otomatik değil",compare("kitabı",poss,poss,[obj],owner=True)["ek35"]==[poss])
    check("Türetim ve belirtme",rival(na,sa,key("karşılaştır","VERB","VN_MA",acc,end="NOUN"),owner=True)["level"]==0)
    check("İkinci kişi dışarıda",rival(key("kitap","NOUN","POSS_2_SING"),poss,obj,owner=True) is None)
    adjective=key("as","NOUN","WITH",end="ADJ")
    check("Sıfat dışarıda",rival(poss,poss,adjective,owner=True) is None)
    check("Sıfat rakibi",rival(poss,poss,adjective,owner=True,head=True)["level"]==0)
    check("Sıfat kararı korunur",compare("aslı",poss,poss,[adjective],owner=True,head=True)["ek35"]==[poss])
    check("Eski türetim sınırı",explain(nom,deep,flags())[0]=="türetme")
    check("Eski zarf sınırı",explain(abl,adv,flags())[0]=="eksiz")
    check("Eski ad sınırı",explain(ilk,ilke,flags(base_forms=2))[0]=="eksiz")
    check("Eski hâl sınırı",explain(poss,obj,flags())[0]=="hâl")
    check("Eski sıfat sınırı",explain(poss,adjective,flags())[0]=="sıfat")
    check("Ayrı dış çekim",explain(na,key("karşılaştır","VERB","VN_MA",acc,end="NOUN"),flags())[0]=="hâl")
    check("Ol- sınırı",explain(poss,obj,flags(becoming=True))[0]=="hâl")
    def change(a,b,c,level=0,tied=False,votes=(),witness=None,near="",**kw):
        return contextual(*parse([a,b,c]),dict(votes=[dict(key=k) for k in votes]),
                 dict(root=dict(level=level,stem_forms=1,verb_forms=0)),dict(tied=tied),
                 flags(**kw),dict(before="",marked=False,negative=False,forms=[]),
                 near,(witness or {},{}),"örnek")
    check("Belirleyici ve türetim",change(nom,stem,nom,1,det=True)[0]["key"]==stem)
    check("Tamlayan varsa sınır",not change(nom,stem,nom,1,det=True,owner=True))
    check("Uzak ilgi engeli",not change(nom,stem,nom,1,det=True,left_gen=True))
    check("Fiil eksikliği tek başına yetmez",not change(nv,sv,nv,1,det=True))
    search=key("ara","NOUN","POSS_1_SING",dat)
    action=key("ara","VERB","VN_MA",end="NOUN")
    proof=dict(det=True,compound=True,tied=True,votes=[action],witness={"ara":{"aradı"}})
    check("Eşitlikte çekim tanığı",change(search,search,search,**proof)[0]["key"]==action)
    check("Tanıksız eşitlik",not change(search,search,search,**{**proof,"witness":{}}))
    check("Baş yoksa eşitlik",not change(search,search,search,**{**proof,"compound":False}))
    check("Eşitlikte kişi",not change(search,search,search,**{**proof,"left_gen":True}))
    z1=dict(key=deep,level=1,source="yol",reason="yol")
    z2=dict(key=nom,level=2,source="bağ",reason="bağ")
    check("Yüksek kanıt",select([stem],[z1,z2],"ek35")[0]==[nom])
    check("Yol tek başına",select([stem],[z1,z2],"yol35")[0]==[deep])
    check("Bağ tek başına",select([stem],[z1,z2],"bag35")[0]==[nom])
    check("Eşitlikte önceki seçim",select([stem],[z1,dict(z2,level=1)],"ek35")[0]==[stem])
    check("Sıra bağımsızlığı",select([stem],[z1,z2],"ek35")==select([stem],[z2,z1],"ek35"))
    check("Zayıf dar",select([stem],[z1],"dar35")[0]==[stem])
    check("Boş öneriler",select([stem],[],"ek35")[0]==[stem])
    check("İnceleme yolu seçilmez",select([stem],[dict(z1,level=0)],"ek35")[0]==[stem])
    ref=dict(status="multiple",gold_key=obj,selector="match")
    check("Kazanım",transition([poss],[obj],ref)["fixed"]==1)
    check("Kayıp",transition([obj],[poss],ref)["lost"]==1)
    check("Başka yanlış",transition([poss],[stem],ref)["wrong_again"]==1)
    check("Koruma",transition([obj],[obj],ref)["retained"]==1)
    check("Puan dışı",state([obj],dict(ref,status="pos_gap"))=="ölçülemedi")
    return passed
