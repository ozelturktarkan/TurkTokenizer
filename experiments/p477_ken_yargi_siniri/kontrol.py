"""Yalnız kullanıcı koşusunda. Sınırlar ve önceki kararlar için küçük karşılaştırmalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import evaluate, window
from .hazirla import require


def tests():
    rules,passed = Rules(),[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def seq(words,sid="z.1",cut=None):
        return [dict(address=f"{sid}/{i}",raw=w,word=bool(keys),keys=keys,complete=bool(keys),
                     group=int(cut is not None and i>=cut)) for i,(w,*keys) in enumerate(words)]
    def run(words,prior=None,i=0,cut=None,branch="K12.1",external=False):
        units = seq(words,cut=cut)
        v = units[i]
        old = dict(position=v["address"],raw=v["raw"],kept=v["keys"],branch=None,
                   reason="önce",frame=None,anchor=None,anchor_keys=[],supported=[],applied=False)
        if prior is not None:
            old.update(branch=branch,anchor="z.2/2" if external else units[prior]["address"],
                       anchor_keys=units[prior]["keys"])
        return evaluate(units,i,old,rules)
    def link(*args,**kw):
        return run(*args,**kw)[1]["anchor"]
    ken = key("oku","VERB","TAM_AOR","CONV_KEN",end="ADV")
    read = ("Okurken",ken,key("okur","NOUN","COP_WHILE",end="ADV"))
    came = ("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    choose = ("seçin",key("seç","VERB","TAM_IMP","AGR_2_PLUR"))
    said = ("anlattı",key("anlat","VERB","TAM_PAST","AGR_3_SING"))
    obj = ("kitabı",key("kitap","NOUN","CASE_ACC"))
    name = ("Bakan",key("bakan","PROPN"),key("bak","VERB","PART_AN",end="ADJ"))
    ali = ("Ali",key("ali","PROPN"))
    noun = ("çocuk",key("çocuk","NOUN"))
    other = ("yanıt",key("yanıt","NOUN"))
    part = ("bekleyen",key("bekle","VERB","PART_AN",end="ADJ"))
    gen = ("çocuğun",key("çocuk","NOUN","CASE_GEN"))
    dik = ("gördüğünü",key("gör","VERB","PART_DIK","POSS_3_SING","CASE_ACC",end="NOUN"))
    abl = ("kaldığından",key("kal","VERB","PART_DIK","POSS_3_SING","CASE_ABL",end="NOUN"))
    adj = ("yazdığınız",key("yaz","VERB","PART_DIK","POSS_2_PLUR",end="ADJ"))
    comma,period,q = (",",),(".",),('"',)
    phrase = [read,name,ali,came,period]
    local,full = run(phrase,1)
    check("Unvan ve ad",local["anchor"]=="z.1/3" and local==full)
    check("Adaylar korunur",full["kept"]==list(read[1:]) and full["supported"]==[ken] and not full["applied"])
    check("Yüklem yolu",full["anchor_keys"]==[came[1]])
    check("Ad dizisi yok",link([read,name,noun,came],1)=="z.1/1")
    check("Özne ve nesne",link([read,part,noun,other,came,period],1)=="z.1/4")
    check("İyelik öbeği",link([read,part,gen,other,came],1)=="z.1/1")
    check("Tek yalın ad",link([read,part,noun,came],1)=="z.1/1")
    check("Koşullu yardımcı",link([read,("gidecek",key("git","VERB","TAM_FUT","AGR_3_SING")),
          ("olsaydı",key("ol","VERB","TAM_COND","COP_PAST","AGR_3_SING")),came],1)=="z.1/2")
    hom = ("yazar",key("yazar","NOUN"),key("yaz","VERB","TAM_AOR","AGR_3_SING"))
    becomes = ("olur",key("ol","VERB","TAM_AOR","AGR_3_SING"))
    check("Sayı birimi",link([read,("üç",key("üç","NUM")),hom,becomes],2)=="z.1/3")
    check("Sayı yok",link([read,hom,becomes],1)=="z.1/1")
    check("İçerik ve aktarım",link([read,dik,said],1)=="z.1/2")
    check("İçerik tek başına",link([read,dik,came],1)=="z.1/1")
    check("İki virgül",link([read,comma,dik,comma,came],2)=="z.1/4")
    check("İlgi ve ayrılma",link([read,gen,abl,came],2)=="z.1/3")
    check("Ayrılma tek başına",link([read,abl,came],1)=="z.1/1")
    check("Edatla ayrılma",link([read,abl,("ötürü",),came],1)=="z.1/3")
    check("İçerikte emir",link([read,adj,obj,choose],1)=="z.1/3")
    check("Emir yok",link([read,adj,obj,came],1)=="z.1/1")
    check("Ara aktarım",link([read,(":",),("-",),ali,comma,said,(";",),came],7)=="z.1/5")
    passive = ("okunacak",key("oku","VERB","VOICE_PASS","PART_FUT",end="ADJ"))
    check("Edilgen niteleme",link([read,passive,noun,came],1)=="z.1/3")
    inf = ("bulmak",key("bul","VERB","INF_MAK",end="NOUN"))
    check("Amaç öbeği",link([read,hom,inf,("için",),came],1)=="z.1/4")
    check("Amaç edatı yok",link([read,hom,inf,came],1)=="z.1/1")
    duration = ("aylardır",key("ay","NOUN","NUMBER_PL","COP_GENERAL","AGR_3_SING",end="VERB"))
    check("Süre",link([read,duration,part,noun,came],1)=="z.1/4")
    act = ("gelmesi",key("gel","VERB","VN_MA","POSS_3_SING",end="NOUN"))
    plural = ("beklenenler",key("bekle","VERB","VOICE_PASS","PART_AN","NUMBER_PL",end="NOUN"))
    ls = [read,act,plural,comma,came]
    a,b = run(ls,4)
    check("Adlaşma yalnız son koşulda",a["anchor"]=="z.1/4" and b["anchor"]=="z.1/2")
    check("Liste sınırı yok",link([read,act,plural,came],3)=="z.1/3")
    check("Dolaylı soru",link([read,("mi",),adj,act,came],4)=="z.1/2")
    check("Amaç öncesi içerik",link([read,dik,other,inf,("için",),came],5)=="z.1/1")
    check("Eşgüdümlü zaman",link([read,("ve",),read,part,noun,came],5)=="z.1/3")
    check("Eşgüdüm yok",link([read,comma,read,part,noun,came],5)=="z.1/5")
    without = ("sormadan",key("sor","VERB","CONV_MADAN",end="ADV"))
    neg = ("kalamayan",key("kal","VERB","ABILITY","POLARITY_NEG","PART_AN",end="ADJ"))
    check("Yetersizlik",link([obj,read,without,neg],i=1)=="z.1/3")
    check("Çerçevesiz yetersizlik",link([read,without,neg]) is None)
    check("Olumsuzluk yok",link([obj,read,without,part],i=1) is None)
    clause = ("okuduğunun",key("oku","VERB","PART_DIK","POSS_3_SING","CASE_GEN",end="NOUN"))
    poss = ("metnini",key("metin","NOUN","POSS_3_SING","CASE_ACC"))
    check("Alıntı öncesi içerik",link([clause,("de",),poss,read,q,came],i=3)=="z.1/0")
    check("İyelik yok",link([clause,obj,read,q,came],i=2) is None)
    check("Alıntı yok",link([clause,poss,read,came],i=2) is None)
    check("Sınır aşılmaz",link(phrase,1,cut=3)=="z.1/1")
    check("Alıntı korunur",link(phrase,1,external=True)=="z.2/2")
    check("Önceki sol baş",link([came,read,name,ali,came],0,i=1)=="z.1/0")
    check("Başka dal",link(phrase,1,branch="K12.2")=="z.1/1")
    check("Aday yok",link([("Okurken",),name,ali,came],1)=="z.1/1")
    check("Yargı sonu",window(seq([read,came,period,said]),0)==[1])
    check("Alıntı içi atlanır",window(seq([read,q,came,q,said]),0)==[4])
    check("Ara cümle atlanır",window(seq([read,("-",),came,("-",),said]),0)==[4])
    check("Bağlaç engeli",window(seq([read,came,("ama",),said]),0)==[1])
    dat = ("eve",key("ev","NOUN","CASE_DAT"))
    loc = ("evde",key("ev","NOUN","CASE_LOC"))
    desc = ("memnun",key("memnun","ADJ"))
    source = ("işten",key("iş","NOUN","CASE_ABL"))
    aux = ("olan",key("ol","VERB","PART_AN",end="ADJ"))
    check("Sıfat ve yardımcı",link([read,source,desc,aux,ali,came],5)=="z.1/2")
    check("Ayrılma eksik",link([read,loc,desc,aux,ali,came],5)=="z.1/5")
    check("İyelikli eylem",link([read,dat,act,("çok",),dat,becomes],5)=="z.1/2")
    check("Eylemin yönü yok",link([read,loc,act,("çok",),dat,becomes],5)=="z.1/5")
    cop = ("amacıydı",key("amaç","NOUN","POSS_3_SING","COP_PAST","AGR_3_SING",end="VERB"))
    check("Ad yüklemi ve eylem adı",link([read,obj,act,gen,cop],4)=="z.1/2")
    check("Nesnesiz öbek",link([read,loc,act,gen,cop],4)=="z.1/4")
    amb = ("yakın",key("yakın","ADJ"),key("yak","VERB","TAM_IMP","AGR_2_PLUR"))
    check("Yönelmeli sıfat",link([read,dat,amb,noun,dat,other,period],2)=="z.1/5")
    check("Yüklemden önce yönelme yok",link([read,dat,amb,noun,loc,other,period],2)=="z.1/2")
    return passed
