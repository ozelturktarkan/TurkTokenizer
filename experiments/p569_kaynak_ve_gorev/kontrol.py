"""Yalnız başlatıcının çalıştıracağı yapay öbek ve kimlik sınamaları."""
from dataclasses import replace
from .hazirla import require,pack
from .kural import Word,PLACE,FREQ,NOUN,PART,ADJ,ADV,READINGS,find,evidence,nominal,participle,finite
from .olcum import check_projection,review_note

def tests(cfg):
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def unit(raw,pos="NOUN",tags=(),end=None):
        k=pack([raw,pos,[[t,"-"] for t in tags],end or pos])
        return Word(raw,0,len(raw),0,k,(k,))
    def locate(items,gap=" "):
        words=[]
        text=""
        for i,w in enumerate(items):
            text+=gap if i else ""
            words.append(replace(w,index=i,start=len(text),end=len(text)+len(w.raw)))
            text+=w.raw
        return list(find(text,words))
    loc=unit("kentte",tags=("CASE_LOC",))
    place=unit("yer")
    area=unit("alan")
    town=unit("köy")
    proper=unit("Deniz'e","PROPN",("CASE_DAT",))
    adjective=unit("yeşil","ADJ")
    pred=unit("kaldı","VERB",("TAM_PAST","AGR_3_SING"))
    pp=unit("duran","VERB",("PART_AN",),"ADJ")
    conj=unit("ve","CONJ")
    comma=unit(",","PUNCT")
    stop=unit(".","PUNCT")
    freq=unit("sık","ADJ")
    check("Örnek sayısı",cfg["groups"]=={PLACE:5,FREQ:10} and cfg["phrases"]==10)
    check("Toplam",cfg["original"]+cfg["extra"]==15 and cfg["outside"]+15==sum(cfg["words"].values()))
    check("Engel toplamı",cfg["former_blocks"]+cfg["new_blocks"]==cfg["blocked"]==27)
    check("Çıktı sabit",cfg["source_labels_fixed"] and not cfg["rescore"] and not cfg["alternative_emitted"])
    check("Aday eşlemesi",READINGS[PLACE]==(NOUN,PART) and READINGS[FREQ]==(ADJ,ADV))
    check("Ad başı",nominal(town.p) and nominal(proper.p))
    check("Yüklemli ad",nominal(unit("yoldur","NOUN",("COP_GENERAL","AGR_3_SING"),"VERB").p))
    check("Fiili ayır",finite(pred.p) and not finite(pp.p) and participle(pp.p))
    check("Baş eksik",not evidence(PLACE,loc,[])["supported"])
    check("Sol kanıt eksik",not evidence(PLACE,None,[town])["supported"])
    check("Başka hâl",not evidence(PLACE,proper,[town])["supported"])
    check("Özel adlı baş",evidence(PLACE,loc,[proper])["head"]==proper.raw)
    check("Sol bulunma",evidence(PLACE,loc,[town])["supported"])
    check("Bağlaçta bekle",not evidence(PLACE,loc,[conj,town])["supported"])
    check("Sıralı niteleme",evidence(PLACE,loc,[comma,town,pp,comma,pp,adjective,proper])["head"]==proper.raw)
    check("Ortak baş",evidence(PLACE,loc,[conj,loc,pp,town])["link"]=="ortak baş")
    check("Eş görevli adlar",evidence(PLACE,loc,[town,conj,proper])["head"]=="köy ve Deniz'e")
    check("Cümle sınırı",not evidence(PLACE,loc,[stop,town])["supported"])
    check("Yüklemi aşma",not evidence(PLACE,loc,[pred,town])["supported"])
    check("Yalnız alan sayılır",len(locate([loc,place,area,town]))==1)
    check("Başın konumu",locate([loc,place,area,town])[0][1]["head_start"]==len("kentte yer alan "))
    check("Hedefin önerisi bağı etkilemez",locate([loc,place,area,town])[0][1]==
          locate([loc,place,replace(area,key=PART,keys=(PART,NOUN)),town])[0][1])
    check("Bitişik yazım",not locate([place,area],gap=""))
    check("Satır sınırı",not locate([place,area],gap="\n"))
    check("İkileme iki sözcük",len(locate([freq,freq,pred]))==2)
    pair=locate([replace(freq,raw="SIK"),freq,town,pp])
    check("Türkçe büyük harf",len(pair)==2 and pair[0][1]["phrase"]==FREQ)
    check("Tek öbek",pair[0][1]==pair[1][1])
    check("Araya ad girmesi",pair[0][1]["head"]==pp.raw and pair[0][1]["link"]=="sıfat-fiil")
    check("Çekimli eylem",evidence(FREQ,None,[pred])["link"]=="çekimli fiil")
    check("En yakın eylem",evidence(FREQ,None,[pp,town,pred])["head"]==pp.raw)
    check("Tek sık",not locate([freq,pred]))
    check("Üçlü tekrar",not locate([freq,freq,freq,pred]))
    check("Virgül araya girer",not locate([freq,comma,freq,pred]))
    check("Noktalama bağı keser",not evidence(FREQ,None,[comma,pred])["supported"])
    check("Bağlaç bağı keser",not evidence(FREQ,None,[conj,pred])["supported"])
    check("Eylem yok",not evidence(FREQ,None,[town])["supported"])
    check("Uzak eylem",not evidence(FREQ,None,[town]*6+[pred])["supported"])
    check("Aday yok",not replace(pred,keys=()).p)
    src=dict(reference=ADV,full_ids=[1])
    alt=dict(key=ADV,ids=[1],status="doğrulandı")
    check("Fiziksel kimlik",check_projection(src,alt))
    check("Farklı anahtar",not check_projection(src,dict(alt,key=ADJ)))
    check("Farklı kimlik",not check_projection(src,dict(alt,ids=[2])))
    check("Eksik kimlik",not check_projection(src,dict(alt,ids=[])))
    check("Yalnız kaynak anahtarı",check_projection(dict(src,full_ids=None),alt))
    check("Etiket sorusu",review_note(PLACE,True,True,True,False)=="ad etiketini gözden geçir")
    check("Dilbilgisel karşılık",review_note(PLACE,True,True,False,True)=="sıfat-fiil ile uyumlu")
    check("Etiket zorlanmaz",review_note(FREQ,True,True,False,True)==review_note(FREQ,True,True,True,False))
    check("Kanıt yetersiz",review_note(PLACE,False,True,True,False)=="bağlam yetersiz")
    check("Aday sorunu",review_note(PLACE,True,False,True,False)=="aday veya kimlik incelemesi")
    return passed
