"""Yalnız kullanıcının başlattığı koşuda yürütülen yapay denetimler."""
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p514_iyelik_train_aktarimi.bag import paired
from .bag import SECOND,THIRD,kind,examine,combine,senin
from .hazirla import require
from .olcum import counts,label
from .rapor import rate


def tests():
    names=[]
    def check(name,ok):
        require(ok and name not in names,name)
        names.append(name)
    def form(pos="NOUN",*events,end=None,root="ad"):
        return key([root,pos,[(m,"-") for m in events],end or pos])
    def make_pair(pos="NOUN",*prefix,case="CASE_ACC"):
        return [form(pos,*prefix,p,case,end="NOUN") for p in (SECOND,THIRD)]
    def verb(*events,end="VERB"):
        return form("VERB",*events,end=end)
    nominal=make_pair()
    participle=make_pair("VERB","PART_DIK")
    zero=make_pair("VERB","PART_DIK","ZERO_NOUN")
    future=make_pair("VERB","PART_FUT")
    vn=make_pair("VERB","VN_MA")
    pr=form("PRON","CASE_GEN",root="sen")
    se=form("NOUN","CASE_GEN",root="se")
    gen=form("NOUN","CASE_GEN")
    poss=form("NOUN",THIRD)
    adv=form("ADV")
    adj=form("ADJ")
    inf=verb("INF_MAK",end="NOUN")
    v=verb("TAM_PROG1","AGR_2_SING")
    q=[form("PRON"),adv,adj,form("NOUN"),form("CONJ")]
    basic={"Senin":[pr,se],"senin":[pr],"ne":q,"okumak":[inf,adv],"hızlı":[adj],
           "hemen":[adv],"öteki":[adj,form()],"evin":[gen],"evini":nominal,
           "alıyor":[verb("TAM_PROG1","AGR_3_SING")],"alıyorsun":[v],"bazı":[adj,form("CONJ")],
           "gibi":[form("ADP")],"sözün":[form("NOUN",SECOND)],"evinde":make_pair(case="CASE_LOC")}
    def inspect(prefix="Senin ne okumak",target=None,extra=(),suffix="",change=None):
        target=participle+zero if target is None else target
        lex={**basic,"hedef":target+list(extra),**(change or {})}
        before=prefix.split()
        return examine(before+["hedef"]+suffix.split(),len(before),paired(target),lex)
    def hit(*args,**kwargs):
        return inspect(*args,**kwargs)["signal"]==SECOND
    check("Sen zamiri",senin([pr,se]))
    check("Ad tek başına",not senin([se]))
    check("Başka zamir",not senin([form("PRON","CASE_GEN",root="o")]))
    check("Eksiz zamir",not senin([form("PRON",root="sen")]))
    check("İki fiilimsi görünümü",kind(paired(participle+zero))=="fiilimsi")
    check("Yalın ad",kind(paired(nominal))=="ad")
    check("Çoğul ad",kind(paired(make_pair("NOUN","NUMBER_PL")))=="ad")
    check("Farklı başlar",kind(paired(participle+nominal))=="karma")
    check("Soru ve mastar",hit())
    check("Birden çok aday",hit(change={"Senin":[se,pr]}))
    check("Yalnız mastar",hit("senin okumak",future))
    check("Eylem adı",hit("senin hemen",vn))
    check("Zarf ve mastar",hit("Senin hemen okumak"))
    check("Sıfatlı ad",hit("senin hızlı",nominal))
    check("Dört ara sözcük",hit("senin hemen hemen ne okumak"))
    check("Pencere dışı",not hit("senin hemen hemen hemen ne okumak"))
    check("Zamir yolu eksik",not hit(change={"Senin":[se]}))
    check("Zamir adı var okuma yok",not hit(change={"Senin":[]}))
    check("Başta",not hit(""))
    check("Bitişik önceki kurala ait",not hit("senin") and inspect("senin")["gap"]==0)
    check("Başka sahip",not hit("onun hızlı",nominal))
    check("Araya kişi zamiri",not hit("senin onun hemen"))
    check("Dönüşlülük",not hit("senin kendi hızlı",nominal))
    check("Nokta",not hit("senin . hemen"))
    check("Virgül",not hit("senin , hemen"))
    check("Bağlaç",not hit("senin ve hızlı",nominal))
    check("Bağlaç adayı",not hit("senin bazı",nominal))
    check("İlgeç",not hit("senin gibi hızlı",nominal))
    check("Rakip genitif",not hit("senin evin hızlı",nominal))
    check("Önceki iyelik",not hit("senin sözün hızlı",nominal))
    check("Önceki baş",not hit("senin evini hemen"))
    check("Ara yüklem",not hit("senin alıyor hemen"))
    check("Eksik komşu",not hit("senin belirsiz"))
    check("Yalın ad rakibi",not hit("senin öteki",nominal))
    check("Mastar ve yalın ad",not hit("senin okumak",nominal))
    check("Soru eksik mastar",not hit("senin ne"))
    check("Soru mastar sırası",not hit("senin okumak ne"))
    check("Birden çok mastar",not hit("senin okumak okumak"))
    check("Karma başta ertele",not hit(target=participle+nominal))
    check("Çift olmayan baş",not hit(target=participle[:1]))
    check("Hedefte yüklem",not hit(extra=[v]))
    check("Hedefte emir",not hit(extra=[verb("TAM_IMP","AGR_2_PLUR")]))
    check("Hedefte zarf",not hit(extra=[adv]))
    check("Hedefte ilgeç",not hit(extra=[form("ADP")]))
    check("Sağdaki kişi tanısal",not hit("",nominal,suffix="alıyorsun")
          and inspect("",nominal,suffix="alıyorsun")["predicate"]=="ikinci tekil")
    check("Sağ öbek sınırı",not inspect("",nominal,suffix=", alıyorsun")["predicate"])
    check("Dış ilgi",inspect("evin")["local"]=="ilgi adayı")
    check("İç kişi ile dış ilgi",inspect("evin",change={"evin":[form("NOUN","POSS_2_PLUR","CASE_GEN")]})["local"]=="iç iyelik ve dış ilgi")
    check("Özel ad tamlayanı",inspect("Ada’nın",change={"Ada’nın":[form("PROPN","CASE_GEN")]})["local"]=="kesmeli özel ad ve ilgi")
    check("Özel ad öbeği",inspect("Örnek Grubu",change={"Grubu":[poss]})["local"]=="özel ad dizisi adayı")
    check("Yakınlık engeli görmüyor",inspect("senin , hemen")["loose"]==SECOND)
    check("Eski ikinci tekil",combine(SECOND,"")["person"]==SECOND)
    check("Eski üçüncü tekil",combine(THIRD,SECOND)["person"]==THIRD and combine(THIRD,SECOND)["conflict"])
    check("İki uyumlu ipucu",not combine(SECOND,SECOND)["conflict"])
    check("Ek öneri",combine("",SECOND)["source"]=="uzak bağ")
    check("Çekimser",not combine("","")["person"])
    check("Önceki uyuşmazlık",label("eş çift",SECOND,THIRD)=="uyuşmazlık")
    check("Karşılaştırma",label("eş çift",THIRD,"")=="karşılaştırma")
    check("Eksik kaynak",label("kaynak yolu eksik",SECOND,THIRD)=="dış kontrol")
    check("Yeni dış risk",label("başka yol","","")=="dış erteleme")
    examples=[dict(reference=who,previous="",loose=SECOND,signal=SECOND,**combine("",SECOND))
              for who in (SECOND,THIRD)]
    check("İki yön",counts(examples)["combined"]["mismatch"]==counts(examples)["combined"]["agreement"]==1)
    check("Boş grup",counts([])["new"]==0 and rate(0,0)=="—")
    return names
