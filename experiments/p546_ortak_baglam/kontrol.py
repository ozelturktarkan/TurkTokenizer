"""Yalnız kullanıcı başlatıcısında çalışan yapay örnekler ve kayıt denetimleri."""
from .baglam import Word,decide,lower,path,window
from .hazirla import require,previous
from .tarama import physical
from .olcum import match,transition


def checks():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        seq=[s if isinstance(s,tuple)else (s,"-") for s in tags]
        return previous.pack([root,pos,seq,end or pos])
    def w(text,*keys):
        return Word(text,tuple(path(k)for k in keys))
    def choose(a,b,l=(),r=(),raw="örnek"):
        return decide(raw,l,r,a,[a,b])["proposal"]
    n=key("kitap","NOUN")
    book=w("kitap",n)
    comma=w(",")
    verb=w("okudu",key("oku","VERB","TAM_PAST","AGR_3_SING"))
    adj=w("eski",key("eski","ADJ"))
    noun=key("oku","VERB",("PART_DIK","NOUN"),"POSS_1_SING",end="NOUN")
    attr=key("oku","VERB",("PART_DIK","ADJ"),"POSS_1_SING",end="ADJ")
    check("Türkçe harf",lower("IŞIĞI İLE")=="ışığı ile")
    check("Kanonik sıra",path(noun).tags==("PART_DIK","POSS_1_SING"))
    check("Tamamlanmamış komşu",not window([Word("kitap",(),False),book]))
    check("Ad başı",choose(noun,attr,r=[book])==attr)
    check("Araya sıfat",choose(noun,attr,r=[adj,book])==attr)
    check("Belirleyici",choose(noun,attr,r=[w("bir"),book])==attr)
    check("Virgül",choose(noun,attr,r=[comma,book])==noun)
    check("İlgeç",choose(noun,attr,r=[w("için"),book])==noun)
    check("Bağlaç sınırı",choose(noun,attr,r=[w("ve"),book])==noun)
    check("Boş sağ",choose(noun,attr)==noun)
    check("Farklı kişi",choose(noun,key("oku","VERB",("PART_DIK","ADJ"),"POSS_2_SING",end="ADJ"),r=[book])==noun)
    check("Dış hâl",choose(key("oku","VERB",("PART_DIK","NOUN"),"POSS_1_SING","CASE_GEN",end="NOUN"),
                            attr,r=[book])!=attr)
    check("Rakip sırasından bağımsız",decide("okuduğum",[],[book],noun,[noun,attr,n])==
          decide("okuduğum",[],[book],noun,[n,attr,noun]))
    check("Tek aday",decide("kitap",[],[],n,[n])["reason"]=="no_rule")
    a=key("yol","NOUN","POSS_3_SING","CASE_ACC")
    b=key("yol","NOUN","POSS_2_SING","CASE_ACC")
    check("Açık sahip",choose(a,b,[w("senin")])==b)
    check("Kişi yok",choose(a,b)==a)
    check("İyelik sınırı",choose(a,b,[comma,w("senin")])==a)
    check("Uzak tamlayan",choose(a,b,[adj,w("senin")])==b)
    check("Başka tamlayan",choose(a,b,[w("evin",key("ev","NOUN","CASE_GEN")),w("senin")])==a)
    check("Kökleri karıştırma",choose(a,key("el","NOUN","POSS_2_SING","CASE_ACC"),[w("senin")])==a)
    def reported(root,pl):
        return key(root,"VERB",("PART_DIK","NOUN"),*(["NUMBER_PL"] if pl else []),"POSS_3_PLUR","CASE_ACC",end="NOUN")
    x,y=reported("git",True),reported("git",False)
    twin=w("döndüklerini",reported("dön",False))
    check("Koşut yan cümle",choose(x,y,r=[w("ve"),twin,verb])==y)
    check("Yüklem eksik",choose(x,y,r=[comma,twin])==x)
    check("Dönem sonu",choose(x,y,r=[w("."),twin,verb])==x)
    check("Sayı koruması",choose(x,y,l=[w("birkaç")],r=[comma,twin,verb])==x)
    loc=key("yol","NOUN","POSS_3_SING","CASE_LOC",("COP_GENERAL","VERB"),"AGR_3_SING",end="VERB")
    quality=key("yolunda","ADJ",("COP_GENERAL","VERB"),"AGR_3_SING",end="VERB")
    check("Nitel değerlendirme",choose(loc,quality,[w("açıdan"),w("her")])==quality)
    check("Gerçek yer",choose(loc,quality,[w("kasabanın")])==loc)
    plain=key("genç","NOUN","NUMBER_PL")
    zero=key("genç","ADJ",("ZERO_NOUN","NOUN"),"NUMBER_PL",end="NOUN")
    check("Derece",choose(plain,zero,[w("daha")])==zero)
    check("Adlaşma belirsiz",choose(plain,zero)==plain)
    neg=("POLARITY_NEG",("PART_AN","ADJ"))
    passive=key("aç","VERB",("VOICE_PASS","VERB"),*neg,end="ADJ")
    lexical=key("açıl","VERB",*neg,end="ADJ")
    person=w("öğrenci",key("öğrenci","NOUN"))
    dat=w("okula",key("okul","NOUN","CASE_DAT"))
    check("Kişi ve yönelme",choose(passive,lexical,[dat],[person])==lexical)
    check("Edilgen fail",choose(passive,lexical,[dat,w("tarafından")],[person])==passive)
    check("Cansız baş",choose(passive,lexical,[dat],[book])==passive)
    check("Etkin ipucu yok",choose(passive,lexical,[],[person])==passive)
    able=key("gel","VERB","ABILITY","TAM_AOR","AGR_3_SING")
    modal=w("gelebilir",able)
    split=w("gelebilir",key("gel","VERB","ABILITY",("PART_AOR","ADJ"),end="ADJ"),
            key("gelebil","VERB","TAM_AOR","AGR_3_SING"))
    check("Yeterlik ve çekim tek yolda",choose(passive,lexical,[],[person,w("de"),modal])==lexical)
    check("Rakiplerden birleşik kanıt yasak",choose(passive,lexical,[],[person,w("de"),split])==passive)
    check("Yeterlikte öbek sınırı",choose(passive,lexical,[],[person,w("de"),comma,modal])==passive)
    pron=key("bu","PRON")
    det=key("bu","DET")
    check("İşaret sıfatı",choose(pron,det,r=[book])==det)
    check("Zamir korunur",choose(pron,det,r=[w("da"),book])==pron)
    check("Büyük harf",choose(key("sarı","ADJ"),key("sarı","PROPN"),r=[book],raw="Sarı")==key("sarı","ADJ"))
    conj=key("gerek","CONJ")
    pred=key("gerek","VERB","TAM_AOR","AGR_3_SING")
    check("Tekrarlı yapı",choose(pred,conj,[dat,w("Gerek")],[dat,verb],"gerek")==conj)
    check("Tekrar yetmez",choose(pred,conj,[dat,w("Gerek")],[book,verb],"gerek")==pred)
    check("Eksik yargı",choose(pred,conj,[dat,w("Gerek")],[dat],"gerek")==pred)
    check("Tekrar yok",choose(pred,conj,[dat],[dat,verb],"gerek")==pred)
    # İki farklı sıfat çözümünün de destek aldığı yapay rakipler.
    rival2=key("yollu","ADJ",("COP_GENERAL","VERB"),"AGR_3_SING",end="VERB")
    conflict=decide("yolundadır",[w("açıdan"),w("bu")],[],loc,[loc,quality,rival2])
    check("Çatışma ertelemesi",conflict["reason"]=="conflict" and conflict["proposal"]==loc)
    first=decide("okuduğum",[],[book],noun,[noun,attr])
    rec=dict(chosen=noun,ids=[1],candidates=[dict(key=noun,ids=[[1]]),dict(key=attr,ids=[[1]])])
    check("Tür değişir, kimlik aynı",physical(first,rec)["selected"]==attr and physical(first,rec)["ids"]==[1])
    rec["candidates"][1]["ids"]=[[2],[3]]
    check("Fiziksel erteleme",physical(first,rec)["physical_deferred"] and physical(first,rec)["selected"]==noun)
    rec["candidates"][1]["ids"]=[[2]]
    check("Tek fiziksel yol",physical(first,rec)["ids"]==[2])
    check("DEV kanonik",match(attr,[1],attr,None))
    check("Web dizi zorunlu",not match(attr,[1],attr,[2]))
    check("Web anahtar zorunlu",not match(noun,[1],attr,[1]))
    check("Eşleşme koruma",transition(True,True,False)=="retained")
    check("Kayıp",transition(True,False,True)=="loss")
    check("Kazanım",transition(False,True,True)=="gain")
    check("Başka uyuşmazlık",transition(False,False,True)=="other_mismatch")
    check("Sabit uyuşmazlık",transition(False,False,False)=="unchanged_mismatch")
    return passed
