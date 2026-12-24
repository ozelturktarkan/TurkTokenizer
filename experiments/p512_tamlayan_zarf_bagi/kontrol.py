"""Yapay örnekler yalnız kullanıcının başlattığı koşuda sınanır."""
from experiments.p510_kok_siniri_cekim.bag import key
from experiments.p511_bulunma_iyelik.kisi import paired
from .hazirla import require
from .bag import inspect,SECOND,THIRD,GEN,parse,verbal,owner,action,finite,gap

ACC="CASE_ACC"
DAT="CASE_DAT"


def tests():
    names=[]
    def check(name,ok):
        require(ok and name not in names,name)
        names.append(name)
    def make(*seq,start="NOUN",end=None):
        return key(["örnek",start,[(m,"-") for m in seq],end or start])
    def verb(*seq,end="NOUN"):
        return make(*seq,start="VERB",end=end)
    def tag(*seq,end="NOUN"):
        return parse(verb(*seq,end=end))
    def forms(case=ACC):
        return [make(p,case) for p in (SECOND,THIRD)]
    def baseline(person="",rule="eski"):
        return dict(person=person,rule=rule,proof="kanıt")
    g=make(GEN)
    p=make(SECOND)
    nested=[make(SECOND,GEN),make(THIRD,GEN)]
    ambiguous=[g,p]
    adv=make(start="ADV")
    adj=make(start="ADJ")
    adp=make(start="ADP")
    act=verb("TAM_PAST","AGR_3_SING",end="VERB")
    v=verb("VN_MA",THIRD,ACC)
    part=verb("PART_DIK",THIRD)
    second=verb("VN_MA",SECOND)
    def run(left=ambiguous,right=(),is_adv=False,case=ACC,prefix="",old=None,paths=None,extra=()):
        words=([prefix] if prefix else [])+["sol","hedef"]
        i=len(words)-1
        lex={"sol":left,"hedef":forms(case)+([adv] if is_adv else [])+list(extra)}
        for w,keys in right:
            words.append(w)
            lex[w]=keys
        return inspect(words,i,paired(forms(case)) if paths is None else paths,lex,old or baseline())
    def after(*ks):
        return [("sonra",ks)]
    def skip(k,last=part):
        return [("ara",[k]),("sonra",[last])]
    check("Yalın genitif",owner([parse(g)])=="dış ilgi ortak")
    check("İç iyelik dış genitif",owner(list(map(parse,nested)))=="dış ilgi ortak")
    check("İlgi ve iyelik",owner(list(map(parse,ambiguous)))=="yalın iyelik rakibi")
    check("Yalnız iyelik",not owner([parse(p)]))
    check("İlgeç",owner([parse(g),parse(adp)])=="ilgeç rakibi")
    check("Kişi zinciri",verbal(tag("VN_MA",THIRD,ACC))==THIRD)
    check("Çatı",verbal(tag("VOICE_PASS","VN_MA",THIRD))==THIRD)
    check("Gelecek",verbal(tag("PART_FUT","ZERO_NOUN",THIRD))==THIRD)
    check("Adlaşmış sıfat-fiil",verbal(tag("PART_DIK",THIRD))==THIRD)
    check("Sıfat kalmış",not verbal(tag("PART_DIK",THIRD,end="ADJ")))
    check("Başka türetim",not verbal(tag("PART_DIK","A_NESS",THIRD)))
    check("İyelik eksik",not verbal(tag("VN_MA",ACC)))
    check("Kişisiz ad",not verbal(parse(make(THIRD))))
    check("Kip",finite(parse(act)))
    check("Emir tek başına",not finite(tag("TAM_IMP","AGR_2_SING",end="VERB")))
    check("Eylem adı",action([tag("INF_MAK")]))
    check("Ad boşluğu",not gap([parse(make())]))
    check("Yönelme",gap([parse(make(DAT))]))
    check("Çift dışı",run(paths=[])["attachment"]=="çift dışı")
    check("İlgi ortak",run(nested)["person"]==THIRD)
    check("Yakınlık yanlılığı",run()["proximity"]==THIRD and not run()["person"])
    check("Yalın iyelik kanıtsız",not run([p])["person"])
    check("Belirleyici",run(prefix="bir")["person"]==THIRD)
    check("Çekimli eylem",run(right=after(act))["person"]==THIRD)
    check("İlgeç rakibini aşma",not run([g,p,adp],after(act))["person"])
    check("Yalın ad rakibi",not run([g,p,make()],after(act))["person"])
    check("Başka hâl",not run([g,make(DAT)],after(act))["person"])
    check("Kişi kapsamı",not run(nested,prefix="senin")["person"])
    check("Yakında ikinci kişi",run(old=baseline(SECOND))["person"]==SECOND)
    check("Eski ilgi",run([g],old=baseline(THIRD))["person"]==THIRD)
    check("İki olası baş",not run(nested,after(v))["person"])
    check("Zincir",run(nested,after(v),case=GEN)["attachment"]=="zincir")
    check("Sıfat aralığı",run(right=skip(adj),case=GEN)["person"]==THIRD)
    check("Zarf adayı",run([g],after(v),True)["adverb"])
    check("Zarfı yakın baş yapma",not run([g],after(v),True)["person"])
    check("Birinci fiilimsi",run(right=after(v),is_adv=True)["offset"]==1)
    check("Sonraki fiilimsi",run(right=skip(make(DAT)),is_adv=True)["head"]=="sonra")
    check("Zarf ve ara sözcük",run(nested,skip(adv),True)["offset"]==2)
    check("Eski ipucunu geri çek",not run(nested,skip(make(DAT)),True,old=baseline(THIRD))["person"])
    check("Zarf kanıtı yok",run(nested,skip(make(DAT)))["attachment"]=="ertelendi")
    check("Zarf adayı ve durak",not run(nested,is_adv=True)["person"])
    check("İlgi yokken zarf",not run([],after(v),True)["offset"])
    check("İkinci kişi uyumsuz",run(right=after(second),is_adv=True)["right"]=="kişi uymuyor")
    check("İki fiilimsi kişisi",not run(right=after(second,v),is_adv=True)["offset"])
    check("Çekimli rakip",not run(right=after(act,v),is_adv=True)["offset"])
    check("Nokta",not run(right=[(".",[adv]),("sonra",[v])],is_adv=True)["offset"])
    check("Bağlaç",not run(right=[("ve",[adv]),("sonra",[v])],is_adv=True)["offset"])
    check("Arada tamlayan",not run(right=skip(g),is_adv=True)["offset"])
    check("Arada yüklem",not run(right=skip(act),is_adv=True)["offset"])
    check("Eksik komşu",not run(right=[("ilk",[]),("sonra",[v])],is_adv=True)["offset"])
    check("İki boşluk",not run(right=[("a",[adv]),("b",[adv]),("c",[v])],is_adv=True)["offset"])
    check("Birden çok hâl",not run(nested,paths=paired(forms()+forms(DAT)))["person"])
    check("Özgün yol gerekli",not run(nested,paths=paired(forms(DAT)))["person"])
    check("İlk sözcük",not inspect(["tek"],0,paired(forms()),{},baseline())["person"])
    check("Zamir ikinci kişi",inspect(["senin","evini"],1,paired(forms()),{"senin":[g]},baseline(SECOND))["person"]==SECOND)
    check("Zamir çoğul",not inspect(["sizin","evini"],1,paired(forms()),{"sizin":[g]},baseline())["person"])
    check("Zarf önerisi ad seçmez",run(nested,after(part),True)["attachment"]=="ilerideki fiilimsi")
    check("Adaylar korunur",ambiguous==[g,p] and nested==[make(SECOND,GEN),make(THIRD,GEN)])
    return names
