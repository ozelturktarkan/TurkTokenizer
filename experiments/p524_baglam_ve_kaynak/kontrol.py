"""Kullanıcı koşusunda yapay karşı örnekler. Gerçek TRAIN adresleri verilmez."""
import json
from .bag import inspect, possessive_head, parse
from .hazirla import require
from .olcum import compare, transition, PRESENT
from .rapor import describe


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[tag,"-"] for tag in tags],end or pos],ensure_ascii=False)
    def u(word,*keys):
        return dict(raw=word,keys=keys,group=1,joined=True,word=bool(keys),complete=bool(keys))
    def sample(code,raw,base,dar,narrow,extra=(),left=None,right=(),allowed=(),shape=None):
        keys=list(dict.fromkeys([*base,dar,narrow,*extra]))
        sent=[left or u(""),u(raw,*keys),*right]
        return inspect(sent,1,code,list(base),[dar],[shape or dar],[narrow],list(allowed))

    k2,k4,k15,k16="K02.2","K04.2","K15.3","K16.2"
    noun=u("iş",key("iş","NOUN"))
    act=u("yaptı",key("yap","VERB","TAM_PAST","AGR_3_SING"))
    cv=u("etmeden",key("et","VERB","CONV_MADAN",end="ADV"))
    other=u("bekledi",key("bekle","VERB","TAM_PAST","AGR_3_SING"))
    conj=u("ve",key("ve","CONJ"))
    comma=u(",")
    root=key("sert","ADJ","CONV_CASINA")
    adv=key("sertçe","ADV")
    manner=key("sert","ADJ","DERIV_MANNER_CA",end="ADV")
    def ca(*right,extra=(manner,),allowed=(),shape=None):
        return sample(k15,"sertçe",[root],adv,root,extra,right=right,allowed=allowed,shape=shape)
    check("Ad ve yardımcı fiil",ca(noun,act)["ortak"]==[manner])
    check("Fiilimsi yardımcı fiil",ca(noun,cv)["ortak"]==[manner])
    check("Farklı fiil",ca(noun,other)["ortak"]==[root])
    check("Ad eksik",ca(act)["ortak"]==[root])
    check("Tarz adayı eksik",ca(noun,act,extra=())["ortak"]==[root])
    check("Kökler uyuşmuyor",ca(noun,act,extra=[key("başka","ADJ","DERIV_MANNER_CA",end="ADV")])["ortak"]==[root])
    check("Kişi sınırı",ca(noun,act,allowed=[root])["ortak"]==[root])
    check("Yapı önceliği",ca(noun,act,shape=root)["ortak"]==[root])
    check("Kesik komşuluk",ca(noun,dict(act,joined=False))["ortak"]==[root])
    check("Grup değişimi",ca(noun,dict(act,group=2))["ortak"]==[root])
    check("Noktalama",ca(noun,comma,act)["ortak"]==[root])
    check("Bağlaç",ca(noun,conj,act)["ortak"]==[root])
    many=key("çok","ADJ","CONV_CASINA")
    amount=key("çokça","ADV")
    check("Miktar ve tarz ayrılır",sample(k15,"çokça",[many],amount,many,
          [key("çok","ADJ","DERIV_MANNER_CA",end="ADV")],right=[noun,act])["ortak"]==[amount])
    check("İki alternatif",ca(noun,act,extra=[manner,key("sert","ADJ","DERIV_MANNER_CA","CASE_ACC",end="ADV")])["ortak"]==[manner])

    gen=u("okulun",key("okul","NOUN","CASE_GEN"))
    adp=u("için",key("iç","NOUN","CASE_GEN"),key("için","ADP"))
    poss=key("deniz","NOUN","POSS_3_SING")
    adj=key("denizi","ADJ")
    head=u("alanı",key("alan","NOUN","POSS_3_SING"))
    headcase=u("alanına",key("alan","NOUN","POSS_3_SING","CASE_DAT"))
    title=u("Kültür",key("kültür","NOUN"))
    next_title=u("Evi",key("ev","PROPN","POSS_3_SING"))
    dat=u("eserlere",key("eser","NOUN","NUMBER_PL","CASE_DAT"))
    post=u("karşı",key("karşı","ADP"))
    pred=u("olmayan",key("ol","VERB","POLARITY_NEG","PART_AN",end="ADJ"))
    def phrase(*right,left=gen,raw="denizi",narrow=poss,code=k4,extra=(),allowed=()):
        return sample(code,raw,[poss],adj,narrow,extra=extra,left=left,right=right,allowed=allowed)
    check("İyelikli sağ baş",phrase(head)["ortak"]==[adj])
    check("İyelikli ve yönelmeli baş",phrase(headcase)["ortak"]==[adj])
    check("Başka ilgi öbeği",phrase(gen)["ortak"]==[poss])
    check("Tek başına tamlayan yeterli olmaz",phrase(noun)["ortak"]==[poss])
    check("Sağ baş yok",phrase()["ortak"]==[poss])
    check("İlgeç tamlayan olamaz",phrase(head,left=adp)["ortak"]==[poss])
    check("Yönelme tek başına iyelik sağlamaz",phrase(dat,post)["ortak"]==[poss])
    check("İlgeç sonrası iyelik kanıtı",phrase(dat,post,head)["ortak"]==[adj])
    check("İlgeç sonrası sınır",phrase(dat,post,dict(head,joined=False))["ortak"]==[poss])
    check("İlgeçten sonra farklı grup",phrase(dat,post,dict(head,group=2))["ortak"]==[poss])
    check("Başlık ve özel ad",phrase(title,next_title,raw="Denizi")["ortak"]==[adj])
    check("Başlık içi küçük harf sınırı",phrase(title,head,raw="Denizi")["ortak"]==[poss])
    check("Başlıkta noktalama",phrase(title,comma,next_title,raw="Denizi")["ortak"]==[poss])
    check("Önceki sıfat",phrase(head,narrow=adj)["ortak"]==[adj])
    check("Olumsuz ol- sıfat-fiili",phrase(pred,narrow=adj)["ortak"]==[poss])
    check("Olumsuz ol- ve izin",phrase(pred,narrow=adj,allowed=(adj,))["ortak"]==[adj])
    check("Tamlayan yok",phrase(pred,narrow=adj,left=noun)["ortak"]==[adj])
    check("Başka dal",phrase(head,code=k16)["ortak"]==[poss])
    check("Yanlış ek sırası",not possessive_head(parse([key("el","NOUN","CASE_DAT","POSS_3_SING")])[0]))
    check("İkinci kişi",not possessive_head(parse([key("el","NOUN","POSS_2_SING","CASE_DAT")])[0]))
    check("Ayrı adaylar birleştirilmez",phrase(u("ara",key("ara","NOUN","CASE_DAT"),
          key("ara","VERB","VN_MA","POSS_3_SING",end="NOUN")))["ortak"]==[poss])

    det=u("hiçbir",key("hiçbir","DET"))
    neg=u("yoktur",key("yok","ADJ","COP_GENERAL","AGR_3_SING",end="VERB"))
    own=key("ad","NOUN","POSS_1_SING")
    competitor=key("adı","NOUN","POSS_1_SING")
    cop=key("ad","NOUN","COP_PRESENT","AGR_1_SING",end="VERB")
    lex=key("adım","NOUN")
    def first(left=det,right=neg,extra=(cop,),old=(own,competitor)):
        return sample(k2,"adım",old,lex,lex,extra,left,[right])
    check("Bağımsız yokluk yüklemi",first()["ortak"]==[own])
    check("Bildirme desteği yok",first(extra=())["ortak"]==[lex])
    check("Belirleyici yok",first(left=noun)["ortak"]==[lex])
    check("İyelikli sonraki ad",first(right=head)["ortak"]==[lex])
    check("Tek birinci kişi rakibi",first(old=(own,))["ortak"]==[lex])
    check("Çoklu ortak kök",first(extra=[cop,key("adı","NOUN","COP_PRESENT","AGR_1_SING",end="VERB")])["ortak"]==[lex])
    check("Çelişki korunur",inspect([],0,k4,["!"],["!"],["!"],["!"],[])==dict(ortak=["!"]))
    check("Sessiz korunur",inspect([],0,"",[],[],[],[],[])==dict(ortak=[]))
    check("Kaynak ve taslak",compare(lex,lex,lex)=="ikisi")
    check("Yalnız kaynak",compare(lex,lex,own)=="yalnız kaynak")
    check("Yalnız taslak",compare(own,lex,own)=="yalnız taslak")
    check("Üçüncü yol",compare(cop,lex,own)=="diğer")
    check("Kontrolde taslak yok",compare(lex,lex,"")=="")
    check("Rapor anahtarı","POSS_1_SING" in describe(own))
    ref=dict(status=next(iter(PRESENT)),selector="match",gold_key=lex)
    check("Taslak kaynak kaybını silmez",transition([lex],[own],ref)["lost"]==1)
    check("Başka yanlış",transition([cop],[own],ref)["wrong_again"]==1)
    check("Geri kazanım",transition([own],[lex],ref)["fixed"]==1)
    return passed
