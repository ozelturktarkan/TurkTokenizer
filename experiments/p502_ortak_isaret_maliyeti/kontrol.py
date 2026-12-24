"""Başlatıcıya ait küçük tasarım denetimleri. Hazırlıkta çalıştırılmaz."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import read,require,P417
from .bag import (Forms,MODES,adjacent,anchors,combine,compare,data,has_owner,
                  mask,partner,poss)


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def k(word,*tags,start="NOUN",end="NOUN"):
        return json.dumps([word,start,[[t,"-"] for t in tags],end],ensure_ascii=False)
    def u(i,raw,*keys):
        return dict(raw=raw,keys=keys,word=True,complete=True,group=0,address=f"t/{i}")
    forms=Forms(read(P417/"dallar.json")["branches"])
    rules=Rules()
    check("Gözlenebilir dallar",len(forms.specs)==18)
    check("Ayrı kontrol",len(rules.controls)==55)
    check("Dört koşul",len(set(MODES))==4)
    a=k("ev","NUMBER_PL","CASE_GEN")
    b=k("ev","POSS_2_PLUR")
    c=k("oda","POSS_3_SING")
    d=k("oda","POSS_3_SING","CASE_ACC")
    e=k("oda","CASE_ACC")
    check("Tamlayan",has_owner(a))
    check("İkinci kişi tamlayan olamaz",not has_owner(b))
    check("Üçüncü kişi",poss(c)=="POSS_3_SING")
    check("Dış hâl",poss(d)==poss(c))
    check("Yalnız belirtme",poss(e) is None)
    check("Yalın ad",not has_owner(k("ev")) and poss(k("ev")) is None)
    check("Çoğul gövde",data(a)[1]==mask({"ad_cekimi","ad_cogul_kanitli"}))
    check("İyelikte çokluk",not data(b)[1]&mask({"ad_cogul_kanitli"}))
    seq=[u(0,"evlerin",a,b),u(1,"odası",c)]
    check("Bitişik",adjacent(seq,0,1) and adjacent(seq,1,0))
    check("Sınırlar",not adjacent(seq,0,-1) and not adjacent(seq,1,2))
    check("Ayrı grup",not adjacent([seq[0],dict(seq[1],group=1)],0,1))
    check("Aralık",not adjacent([seq[0],dict(seq[1],joined=False)],0,1))
    full,possible=forms.collect(seq,0,mask({"ad_cekimi"}))
    check("Çoğul uzlaşı yok","K05.4" not in full)
    check("Olası çoğul",possible["K05.4"]==[0])
    ctx=anchors(seq,0,possible,rules)
    check("İyelikli sağ ad",ctx["K05.4"]==dict(ix=[0],anchor="t/1"))
    check("Sağ ad yok",not anchors(seq[:1],0,possible,rules))
    check("Belirtme yetmez","K05.4" not in anchors([seq[0],u(1,"odayı",e)],0,possible,rules))
    modes=compare(full,ctx)
    check("Katı kolda ertele",not modes["ortak"]["paths"])
    check("Yol kısıtı",modes["yol"]["paths"]==[0])
    f,p=forms.collect(seq,1,data(c)[1])
    check("İlgi ve iyelik",anchors(seq,1,p,rules)["K04.2"]["ix"]==[0])
    check("Tek biçimin korunması",compare(f,anchors(seq,1,p,rules))["ortak"]["paths"]==[0])
    check("Yüzey tek başına yetmez",not forms.collect([u(0,"ev",a)],0,mask({"ca_bicimi"}))[0])
    adv=k("gel","CONV_MADAN",start="VERB",end="ADV")
    f,p=forms.collect([u(0,"gelmeden",adv)],0,mask({"madan_bicimi"}))
    check("Üç dal bir konum",len(f)==3 and compare(f,{})["yuzey"]["paths"]==[0])
    check("Tek başına zarf-fiil",not anchors([u(0,"gelmeden",adv)],0,p,rules))
    x=k("gel","TAM_AOR",start="VERB",end="VERB")
    y=k("gel","POLARITY_NEG","TAM_AOR",start="VERB",end="VERB")
    pair=[u(0,"gelir",x),u(1,"gelmez",y)]
    check("Karşıt çift ilk",partner(pair,0,x,"K11.1"))
    check("Karşıt çift ikinci",partner(pair,1,y,"K11.2"))
    check("Ters sıra",not partner(pair,0,x,"K11.2"))
    check("Çift farklı kök",not partner(pair,0,x.replace("gel","bak"),"K11.1"))
    check("Çift eylemsiz",not anchors(pair,0,{"K11.1":[0]},rules))
    check("Boş oy",combine({})==dict(paths=[],conflict=False))
    check("Aynı oy",combine({"a":[1],"b":[1]})["paths"]==[1])
    check("Çelişki",combine({"a":[0],"b":[1]})==dict(paths=[],conflict=True))
    check("Kısmi örtüşme",combine({"a":[0,1],"b":[1,2]})==dict(paths=[0,1,2],conflict=False))
    check("Boş alt küme",combine({"a":[],"b":[2]})["paths"]==[2])
    check("Üçlü çelişki",combine({"a":[0,1],"b":[1,2],"c":[0,2]})["conflict"])
    return passed
