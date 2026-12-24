"""Yalnız kullanıcı koşuyu başlatınca yürütülen yapay karşı örnekler."""
import json
from .bag import inspect
from .hazirla import require
from .olcum import transition, PRESENT
from experiments.p522_dar_baglam_denetimi.bag import resolve, parse


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)

    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[tag,"-"] for tag in tags],end or pos],ensure_ascii=False)

    def u(word,*keys):
        return dict(raw=word,keys=keys,group=1,joined=True,complete=bool(keys),word=bool(keys))

    def sample(code,word,old,dar,extra=(),left=(),right=(),allowed=(),shape=None):
        keys=list(dict.fromkeys([*old,dar,*extra]))
        seq=[*left,u(word,*keys),*right]
        return inspect(seq,len(left),code,list(old),[dar],[shape or dar],list(allowed))

    k2,k4,k15,k16="K02.2","K04.2","K15.3","K16.2"
    action=u("konuştu",key("konuş","VERB","TAM_PAST","AGR_3_SING"))
    inf=u("konuşmak",key("konuş","VERB","INF_MAK",end="NOUN"))
    noun=u("yanıt",key("yanıt","NOUN"))
    mark=u(",")
    conj=u("ve",key("ve","CONJ"))
    ca=key("sert","ADJ","CONV_CASINA")
    manner=key("sert","ADJ","DERIV_MANNER_CA",end="ADV")
    adv=key("sertçe","ADV")
    proper=key("sert","PROPN","DERIV_SIMILAR_CA",end="ADJ")
    def how(*right,extras=(manner,),old=(ca,),**kwargs):
        return sample(k15,"Sertçe",old,adv,extras,right=right,**kwargs)
    check("Saydam ek ve yüklem",how(action)["kanit"]==[ca])
    check("Mastar eylem kanıtı",how(inf)["kanit"]==[ca])
    check("Yalın zarf tek başına korunur",how(noun)["ek"]==[adv])
    check("Özel ad rakibi aynı gövde",how(action,old=(ca,proper))["kanit"]==[ca])
    check("Farklı taban",how(action,extras=(key("ılık","ADJ","DERIV_MANNER_CA",end="ADV"),))["kanit"]==[adv])
    check("Tarz yolu eksik",how(action,extras=())["ek"]==[adv])
    check("Başka ad rakibi",how(action,old=(ca,key("sert","NOUN","DERIV_SIMILAR_CA",end="ADJ")))["ek"]==[adv])
    check("Grup sınırı",how(dict(action,group=2))["kanit"]==[adv])
    check("Bağlaç",how(conj,action)["kanit"]==[adv])
    check("Noktalama",how(mark,action)["kanit"]==[adv])
    check("Bağ kesik",how(dict(action,joined=False))["kanit"]==[adv])
    check("Beşinci konum",how(noun,noun,noun,noun,action)["kanit"]==[ca])
    check("Uzak eylem",how(noun,noun,noun,noun,noun,action)["kanit"]==[adv])
    check("Kişi kısıtı",how(action,allowed=(adv,))["ek"]==[adv])
    check("Önceki yapı kararı",how(action,shape=manner)["ek"]==[manner])
    check("Önceki yapıda yeni öneri yok",not how(action,shape=manner)["proof"]["selected"])
    check("Sabit alan",sample(k15,"sertçe",[adv],adv,right=(action,))==dict(kanit=[adv],ek=[adv]))
    check("Çelişki sabit",inspect([],0,k4,["!"],["!"],["!"],[])==dict(kanit=["!"],ek=["!"]))
    check("Sessiz konum sabit",inspect([],0,"",[],[],[],[])==dict(kanit=[],ek=[]))
    preserved=sample(k15,"sadece",[key("sade","ADJ","CONV_CASINA")],key("sadece","ADV"),
           (key("sade","ADJ","DERIV_MANNER_CA",end="ADV"),),right=(noun,action))
    check("Ünlü tabanında zarf",not preserved["proof"]["selected"])
    derived=key("özenli","ADJ","CONV_CASINA")
    check("Aynı kökten +lI",sample(k15,"özenlice",[derived],key("özenlice","ADV"),
          (key("özenli","ADJ","DERIV_MANNER_CA",end="ADV"),key("özen","NOUN","WITH","DERIV_MANNER_CA",end="ADV")),
          right=(action,))["kanit"]==[derived])
    title=u("Paşa",key("paşa","PROPN"))
    room=u("Odası",key("oda","NOUN","POSS_3_SING"))
    adj=key("ak","ADJ")
    name=key("ak","PROPN")
    def title_case(*right):
        return sample(k15,"Ak",[key("a","NOUN","DERIV_SIMILAR_CA",end="ADJ")],adj,[name],right=right)
    check("Ad öbeği",title_case(title,room)["kanit"]==[name])
    check("Baş eksik",title_case(title,noun)["ek"]==[adj])
    check("Baş önünde sınır",title_case(title,mark,room)["ek"]==[adj])

    degree=u("çok",key("çok","ADV"))
    det=u("bir",key("bir","DET"))
    demo=u("bu",key("bu","DET"))
    inst=u("sesle",key("ses","NOUN","CASE_INS"))
    old=key("ser","NOUN","POSS_2_SING")
    nominal=key("serin","NOUN")
    adjective=key("serin","ADJ")
    adverb=key("serin","ADV")
    def rival(left,right,extras=(adjective,)):
        return sample(k2,"serin",[old],nominal,extras,left=left,right=right)["kanit"]
    check("Derece sıfatı",rival([degree],[])==[adjective])
    check("Çokluk öbeği",rival([det,degree],[])==[nominal])
    check("İşaret ve araç hâli",rival([demo],[inst,action])==[adjective])
    check("Tek başına bir ad yeterli olmaz",rival([det],[noun])==[nominal])
    check("Zarf ve ad",rival([det],[noun],[adverb])==[adverb])
    check("Sıfat ve zarf birlikte",rival([degree],[noun],[adjective,adverb])==[nominal])
    check("Araya nokta girer",rival([degree,mark],[])==[nominal])
    half=key("yarım","ADJ")
    check("Ölçü",sample(k2,"yarım",[key("yar","NOUN","POSS_1_SING"),key("yarı","NOUN","POSS_1_SING")],
          key("yarım","NOUN"),[half],right=[u("metre",key("metre","NOUN"))])["kanit"]==[half])

    gen=u("evin",key("ev","NOUN","CASE_GEN"))
    adp=u("için",key("iç","NOUN","CASE_GEN"),key("için","ADP"))
    poss=key("bilgi","NOUN","POSS_3_SING")
    acc=key("bilgi","NOUN","CASE_ACC")
    bare=key("bilgisi","ADJ")
    vn=u("olmasını",key("ol","VERB","VN_MA","POSS_3_SING","CASE_ACC",end="NOUN"))
    cmd=u("seçin",key("seç","VERB","TAM_IMP","AGR_2_PLUR"))
    dest=u("yere",key("yer","NOUN","CASE_DAT"))
    toward=u("doğru",key("doğru","ADP"))
    def owner(left,*right,extras=(acc,),code=k4,word="bilgisi"):
        return sample(code,word,[poss],bare,extras,left=[left],right=right)
    check("Tamlayan ve olma",owner(gen,vn)["kanit"]==[poss])
    check("İlgeç tamlayan sayılmaz",owner(adp,vn)["ek"]==[bare])
    check("Başlık başlangıcı",owner(gen,title,word="Bilgisi")["kanit"]==[poss])
    check("Başlık için tek büyük harf yetmez",owner(gen,title)["kanit"]==[bare])
    check("Emir nesnesi",owner(adp,noun,cmd)["kanit"]==[acc])
    check("Yanlış nesne kökü",owner(adp,cmd,extras=(key("başka","NOUN","CASE_ACC"),))["ek"]==[bare])
    check("Gelecek sıfat-fiili sabit",owner(gen,vn,code=k16)["ek"]==[bare])
    check("İlgeçli öbek tek başına dar kanıta girmez",owner(gen,dest,toward)["kanit"]==[bare])
    check("Ek koşulda ilgeç",owner(gen,dest,toward)["ek"]==[poss])
    check("Ek koşulda öbek sonu",owner(gen,room,conj)["ek"]==[poss])
    check("Sıralama yok",owner(gen,room)["ek"]==[bare])
    check("Ayrı ad ve zarf adayı",owner(gen,noun,noun,room,
          extras=(key("bilgisi","NOUN"),key("bilgisi","ADV")))["kanit"]==[key("bilgisi","NOUN")])
    check("Tek yol şartı",resolve([bare],[],"çoklu",parse([poss,acc]))[0]==[bare])
    ref=dict(status=next(iter(PRESENT)),selector="match",gold_key=poss)
    check("Yanlıştan yanlışa",transition([bare],[acc],ref)["wrong_again"]==1)
    check("Kayıp",transition([poss],[bare],ref)["lost"]==1)
    check("Geri kazanım",transition([bare],[poss],ref)["fixed"]==1)
    check("Koruma",transition([poss],[poss],ref)["retained"]==1)
    return passed
