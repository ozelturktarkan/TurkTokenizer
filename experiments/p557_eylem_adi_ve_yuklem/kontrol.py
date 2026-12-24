"""Yalnız başlatıcıdan çalışır. P556 sınamaları ve yeni karşıtlar."""
import json
from experiments.p556_kosul_kisi_ve_obek.kontrol import checks as previous_checks
from .hazirla import require
from .bag import Word,path,chain,paths,finite,analyze,WINDOW


def checks():
    passed=["P556 · "+s for s in previous_checks()]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def p(root,pos,*tags,end=None):
        return path(json.dumps([root,pos,[a if isinstance(a,tuple) else (a,"-") for a in tags],end or pos],
                               ensure_ascii=False,separators=(",",":")))
    def w(raw,*items):
        return Word(raw,items)
    def vn(*tail,root="oku",start="VERB",prefix=()):
        return p(root,start,*prefix,("VN_MA","NOUN"),*tail,end="NOUN")
    sg,pl="POSS_3_SING","POSS_3_PLUR"
    one=vn(sg)
    many=vn("NUMBER_PL",sg)
    their=vn("NUMBER_PL",pl)
    made=vn(sg,root="düz",start="NOUN",prefix=(("BECOME","VERB"),))
    rival=vn(sg,root="düz",start="ADJ",prefix=(("A_BECOME","VERB"),))
    target=w("okuması",one)
    hal=w("halinde",p("hal","NOUN",sg,"CASE_LOC"))
    dur=w("durumunda",p("durum","NOUN",sg,"CASE_LOC"))
    verb=w("yazar",p("yaz","VERB","TAM_AOR","AGR_3_SING"))
    noun=w("kitap",p("kitap","NOUN"))
    end,comma=w("."),w(",")
    def trial(right,t=target,left=(),old=None):
        return analyze(left,t,right,old)
    def off(right,**kw):
        return trial(right,**kw)["link"]["offset"]
    check("Doğrudan ad yolu",chain(one)["poss"]==sg)
    check("Eylem adı ekinden önce çatı",bool(chain(vn(sg,prefix=(("VOICE_PASS","VERB"),)))))
    check("Yeterlik ve olumsuzluk",bool(chain(vn("NUMBER_PL",pl,prefix=(("ABILITY","VERB"),"POLARITY_NEG")))))
    check("Ad çoğulu",chain(many)["plural"] and chain(many)["poss"]==sg)
    check("İyelik çoğulu",not chain(vn(pl))["plural"] and chain(vn(pl))["poss"]==pl)
    check("İki çoğul",chain(their)["plural"] and chain(their)["poss"]==pl)
    check("Ad kökünden geçiş",chain(made)["start"]=="NOUN")
    check("Sıfat kökünden geçiş",chain(rival)["start"]=="ADJ")
    check("Yapım olmadan ad",chain(vn(sg,start="NOUN")) is None)
    check("Yapım ve kök türü",chain(vn(sg,start="ADJ",prefix=(("BECOME","VERB"),))) is None)
    check("Bozuk yapım hedefi",chain(vn(sg,start="NOUN",prefix=(("BECOME","ADJ"),))) is None)
    check("Dış belirtme",chain(vn("NUMBER_PL","CASE_ACC")) is None)
    check("İyelikten sonra çoğul",chain(vn(sg,"NUMBER_PL")) is None)
    check("İki iyelik",chain(vn(sg,pl)) is None)
    check("Yeniden türetim",chain(vn(("MAKE","VERB"),("PART_AOR","NOUN"),sg)) is None)
    check("Yalnız sıfat-fiil",chain(p("oku","VERB",("PART_DIK","NOUN"),sg,end="NOUN")) is None)
    check("İyeliksiz geçerli aday",chain(vn())["poss"]=="")
    check("Eksik arama",not paths(Word("örnek",(one,),False)))
    check("Tek anahtar",len(paths(w("örnek",one,one)))==1)
    sample=w("okumaları",many,their,vn("NUMBER_PL","CASE_ACC"))
    forms=trial([hal,verb,end],t=sample)
    check("Belirtme rakibi elendi",len(forms["paths"])==2)
    check("Sahip sayısı açık kalır",len(forms["owners"])==2 and forms["numbers"]==[True])
    check("Yüklemden sahip taşınmaz",forms["agreement"]=="belirsiz")
    check("Sıra bağımsız",forms==trial([hal,verb,end],t=Word(sample.raw,sample.paths[::-1])))
    check("İki kök türü korunur",trial([dur,verb,end],t=w("düzleşmesi",made,rival))["base_count"]==2)
    check("İyeliksiz karşıt",off([dur,verb,end],t=w("okuma",vn()))==0)
    check("Eski takdirde kapsamı",not trial([w("takdirde",p("takdir","NOUN","CASE_LOC")),verb,end])["active"])
    check("Yalnız yüzey",off([w("halinde"),verb,end])==0)
    check("Durumunda sınırı",off([dur,verb,end])==2)
    check("Halinde ve virgül",off([hal,comma,verb,end])==3)
    check("Ad öbeği arası",off([hal,noun,comma,noun,verb,end])==5)
    check("Doğrudan yüklem",trial([hal,verb,end])["agreement"]=="aynı")
    cop=w("iyidir",p("iyi","ADJ",("COP_GENERAL","VERB"),"AGR_3_SING",end="VERB"))
    check("Sıfat ve ek fiil",off([dur,cop,end])==2)
    check("İki adaydan birleşmez",not finite(w("örnek",p("iyi","ADJ",("COP_GENERAL","VERB"),end="VERB"),
          p("öz","NOUN","AGR_3_SING",end="VERB"))))
    check("Ek fiilli ad çekimi",bool(finite(w("örnek",p("oku","VERB",("INF_MAK","NOUN"),"CASE_LOC",
          ("COP_GENERAL","VERB"),"AGR_3_PLUR")))))
    check("Nokta geçilmez",off([hal,noun,end,verb,end])==0)
    check("Açık alıntı",off([dur,w('"'),verb,end])==0)
    check("Kısa ad alıntısı",off([dur,w('"'),noun,w('"'),verb,end])==5)
    check("Alıntıda eylem",off([dur,w('"'),verb,w('"'),verb,end])==0)
    check("İkinci koşula geçme",off([hal,target,dur,verb,end])==0)
    check("Tamamlanmayan yazım",off([dur,w("Örnekk"),end])==0)
    check("Eksik arama sonrasında dur",off([dur,Word("örnek",(),False),verb,end])==0)
    check("Pencere sınırı",off([dur]+[noun]*WINDOW+[verb,end])==0)
    check("Çekimsiz son",off([hal,noun,end])==0)
    check("Emir engeli",off([hal,w("yaz",p("yaz","VERB","TAM_IMP","AGR_2_SING")),end])==0)
    ambiguous=w("okur",p("oku","VERB","TAM_AOR","AGR_3_SING"),p("okur","NOUN"))
    check("Ad rakibi",off([dur,noun,ambiguous,end])==0)
    passive=w("alınacak",p("al","VERB",("VOICE_PASS","VERB"),"TAM_FUT","AGR_3_SING"),p("alınacak","NOUN"))
    check("Edilgen gelecek",off([dur,noun,passive,end])==3)
    aux=w("olur",p("ol","VERB","TAM_AOR","AGR_3_SING"),p("olur","NOUN"))
    check("Ad ve yardımcı fiil",off([dur,noun,aux,end])==3)
    check("Yalnız yardımcı fiil rakibi",off([dur,aux,end])==0)
    prog=w("okuyor",p("oku","VERB","TAM_PROG1","AGR_3_SING"))
    but=w("ama",p("ama","CONJ"))
    conj=w("ve",p("ve","CONJ"))
    old=dict(outer=4,outer_keys=finite(verb),local=4)
    joined=trial([hal,prog,but,verb,end],old=old)["link"]
    check("Karşıt yargı",joined["offset"]==2 and joined["alternatives"]==[4])
    check("Ve önünde yerel kanıt yok",off([hal,prog,conj,verb,end],old=old)==4)
    check("Ve önünde yerel eylem",off([hal,target,prog,conj,verb,end],old=dict(old,outer=5,local=2))==3)
    cap=w("Örnek",p("örnek","NOUN"))
    title=Word("Okuması",target.paths)
    mark=Word("Halinde",hal.paths)
    check("Numaralı başlık",off([mark,cap,cap,verb,end],t=title,left=[cap]*4+[w("1")])==0)
    check("Sadece büyük harf",off([mark,cap,cap,verb,end],t=title,left=[cap]*4)==4)
    return passed
