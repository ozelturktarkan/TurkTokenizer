"""Yalnız kullanıcının çalıştırdığı pakete ait sentetik kontroller."""
import json
from context_p21 import Context,Unit,prepare_text
from .bag import FLAGS,BITS,ALL,DIRECT,PAIR,mask,prepare,words,adjacent,InputCheck,CachedProvider
from .izler import sentence
from .hazirla import require


def tests():
    done=[]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)
    def k(*tags,root="kal",start="VERB",end="VERB"):
        return json.dumps([root,start,[[t,"-"]for t in tags],end])
    def batch(*keys,full=True):
        return dict(candidate_keys=tuple(sorted(set(keys))),search_complete=full)
    def single(raw,*keys,full=True):
        return prepare(prepare_text(raw),{0:batch(*keys,full=full)})[0]
    noun=k("NUMBER_PL",root="ev",start="NOUN",end="NOUN")
    bare=k(root="ev",start="NOUN",end="NOUN")
    gen=k("NUMBER_PL","CASE_GEN",root="ev",start="NOUN",end="NOUN")
    left=k("TAM_AOR")
    right=k("POLARITY_NEG","TAM_AOR")
    def pair(gap=" ",a=left,b=right,more=(),full=True):
        text="kalır"+gap+"kalmaz"
        u=[Unit(0,5,"WORD",0,0),Unit(5,5+len(gap),"LAYOUT"),Unit(5+len(gap),len(text),"WORD",0,1)]
        plan=Context(text,tuple(u),(("kalır","kalmaz"),))
        return prepare(plan,{0:batch(a,*more),2:batch(b,full=full)})
    def has(value,name):
        return bool(value & BITS[name])
    check("On iki bit",len(FLAGS)==len(BITS)==12 and ALL==4095)
    check("Üç yüzey",DIRECT==mask(["madan_bicimi","maksizin_bicimi","ca_bicimi"]))
    check("Büyük harf",has(single("OKUMADAN"),"madan_bicimi"))
    check("İnce ünlü",has(single("görmeden"),"madan_bicimi"))
    check("Yoksunluk",has(single("bilmeksizin"),"maksizin_bicimi"))
    check("Sadece son harfler",single("gece")==BITS["ca_bicimi"])
    check("Yüzey olumsuzluk değildir",single("kalma")==0)
    check("Çoğul uzlaşısı",has(single("evler",noun,gen),"ad_cogul_kanitli"))
    check("Dış hâl rakibi",not has(single("evler",noun,gen),"dis_hal_yok"))
    check("Yalın ad",single("ev",bare)==BITS["dis_hal_yok"])
    check("Çoğul rakibi",not has(single("evler",noun,bare),"ad_cogul_kanitli"))
    check("Tür rakibi",single("kalır",left,noun)==0)
    check("Boş aday",single("ev")==0)
    check("Yarım arama",single("evler",noun,full=False)==0)
    check("Yarım aramada yüzey",single("gece",noun,full=False)==BITS["ca_bicimi"])
    check("Üç ad işareti",single("evler",noun)==mask(["ad_cekimi","ad_cogul_kanitli","dis_hal_yok"]))
    check("Olumsuzluk",has(single("kalmaz",right),"olumsuzluk_hedef_fiilde"))
    check("Geniş zaman",has(single("kalırken",k("TAM_AOR","CONV_KEN",end="ADV")),"genis_zaman_govdesi"))
    check("Gelecek sıfat-fiil",has(single("kalacak",k("PART_FUT",end="ADJ")),"gelecek_sifat_fiili"))
    check("Gelecek yüklem rakibi",not has(single("kalacak",k("PART_FUT",end="ADJ"),k("TAM_FUT")),"gelecek_sifat_fiili"))
    check("İlk üye",has(pair()[0],PAIR[1]) and not has(pair()[0],PAIR[2]))
    check("İkinci üye",has(pair()[2],PAIR[2]) and not has(pair()[2],PAIR[1]))
    check("Yatay boşluk",has(pair(" \t")[0],PAIR[0]))
    check("Satır sınırı",not has(pair("\n")[0],PAIR[0]))
    check("Virgül",not has(pair(",")[0],PAIR[0]))
    check("Ayrı taban",not has(pair(b=k("POLARITY_NEG","TAM_AOR",root="gel"))[0],PAIR[0]))
    check("Çift rakibi",not has(pair(more=(noun,))[0],PAIR[0]))
    check("Komşuda yarım arama",not has(pair(full=False)[0],PAIR[0]))
    check("Sıra",not has(pair(a=right,b=left)[0],PAIR[0]))
    check("Eksik komşu",not has(prepare(prepare_text("kalır kalmaz"),{0:batch(left)})[0],PAIR[0]))
    check("Grup sınırı",not adjacent(Context("a b",(Unit(0,1,"WORD",0,0),Unit(2,3,"WORD",1,1)),()),0,1))
    check("Sırası atlanan komşu",not adjacent(Context("a b",(Unit(0,1,"WORD",0,0),Unit(2,3,"WORD",0,2)),()),0,1))
    check("Tekrarlı anahtar",single("evler",noun,noun)==single("evler",noun))
    cache={"kalır":batch(left),"kalmaz":batch(right),"gece":batch(bare)}
    probe=InputCheck()
    provider=CachedProvider(cache)
    def sample(excluded=()):
        return sentence("demo","d",["kalır","kalmaz","gece"],cache,excluded,probe,provider)["positions"]
    values=sample()
    check("Üç kanalda aynı",all(a==b==c for a,b,c,d in values))
    check("A3 yalnız yüzey",values[2][3]==BITS["ca_bicimi"] and values[0][3]==0)
    check("A3 çifti görmüyor",has(values[0][1],PAIR[0]) and not has(values[0][3],PAIR[0]))
    held=sample({"demo/1"})
    check("Ayrı hedef",held[1]=="kontrol")
    check("Ayrı komşu",not has(held[0][0]|held[0][1]|held[0][2],PAIR[0]))
    check("Önbellek dışı",not provider.candidates("tanımsız")["search_complete"])
    check("Kaynak adresten bağımsız",sample()==values)
    return done
