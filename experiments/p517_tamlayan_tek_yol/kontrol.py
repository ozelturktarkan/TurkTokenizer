"""BASLAT.cmd koşusundaki yapay denetimler."""
from experiments.p510_kok_siniri_cekim.bag import key
from .bag import GEN,SECOND,THIRD,genitive,signature,family,describe,examine,combine
from .olcum import check_owner,measure
from .hazirla import require


def tests():
    checks=[]
    def check(name,ok):
        require(ok and name not in checks,name)
        checks.append(name)
    def form(root,*seq,start="NOUN",end="NOUN"):
        return key([root,start,[(m,"-") for m in seq],end])
    target=[form("ev",p,"CASE_ACC") for p in (SECOND,THIRD)]
    other=[form("yer",p,"CASE_ACC") for p in (SECOND,THIRD)]
    def probe(keys,raw=THIRD,gap=-1,extra=(),ps=None):
        return examine(keys,raw,gap,ps or [target],target+list(extra),
                       [target[int(raw==THIRD)]] if raw else [])
    gen=form("okul",GEN)
    other_gen=form("yer",GEN)
    prop=form("okul",GEN,start="PROPN",end="PROPN")
    pron=form("sen",GEN,start="PRON",end="PRON")
    noun=form("okul")
    adj=form("okul",GEN,end="ADJ")
    gen2=form("okul",SECOND,GEN)
    gen3=form("okul",THIRD,GEN)
    poss=form("okul",SECOND)
    plural=form("okul","NUMBER_PL",GEN)
    verb=form("yaz","VN_MA",GEN,start="VERB")
    check("Son olay ilgi",genitive(gen))
    check("Özel ad",genitive(prop))
    check("Eylem adı",genitive(verb))
    check("Zamir",genitive(pron))
    check("İç iyelik",genitive(gen2))
    check("Eksiz ad",not genitive(noun))
    check("İçte kalan ilgi",not genitive(form("ev",GEN,"REL_KI_ADJ","ZERO_NOUN")))
    check("Yalnız iyelik",not genitive(poss))
    check("Son tür uygun değil",not genitive(adj))
    check("Kök eksik",not genitive(form("",GEN)))
    check("Türler korunuyor",signature(verb)==("yaz","VERB","NOUN"))
    check("Kişi alternatifi",family(gen2)==family(gen3))
    check("Çoğulluk korunuyor",family(gen)!=family(plural))
    check("İyelik yokluğu ayrı",family(gen)!=family(gen2))
    check("İç içe kişi ayrı",family(form("ev",THIRD,SECOND,GEN))!=family(form("ev",THIRD,THIRD,GEN)))
    check("Ara çıktı ayrı",family(gen2)!=family(key(["okul","NOUN",[[SECOND,"NOUN"],[GEN,"-"]],"NOUN"])))
    check("Özdeş aday tekilleştirilir",describe([gen,gen])["reason"]=="tek yol")
    check("Tamlayan listesi boş",describe([])["reason"]=="aday yok")
    check("İlgi eksik",describe([poss,noun])["reason"]=="dış ilgi yok")
    check("Rakip kök",describe([gen,other_gen])["reason"]=="ilgi yollarında kök veya tür ayrışıyor")
    check("Rakip tür",len(describe([gen,prop])["identities"])==2 and not probe([gen,prop])["signal"])
    check("Eş kökte rakip çekim",describe([gen,poss])["same_identity"])
    check("Dış hâl rakibi",not probe([gen,poss])["signal"])
    check("Tek yol destekli",probe([gen])["signal"]==THIRD)
    check("İç kişiden bağımsız",probe([gen2,gen3])["signal"]==THIRD)
    check("Birden fazla ek dizisi",not probe([gen2,plural])["signal"])
    check("İki kökün ilgisi",not probe([gen,other_gen])["signal"])
    check("Zamire otomatik üçüncü kişi yok",not probe([pron])["signal"])
    check("Eylem adı tek yolda",probe([verb])["signal"]==THIRD)
    check("Önceki işaret yok",not probe([gen],"")["signal"])
    check("Uzak bağın sahibi",not probe([pron],SECOND,1)["direct"])
    check("Uzak bağ ayrı",not probe([pron],SECOND,1)["signal"])
    check("İkinci kişi üçüncüye dönmez",not probe([gen],SECOND,0)["signal"])
    check("Yalnız çiftler",probe([gen])["narrow"]==THIRD)
    check("Başka hedef adayı",not probe([gen],extra=[noun])["narrow"])
    check("Geniş öneri ayrı",probe([gen],extra=[noun])["signal"]==THIRD)
    check("İki çiftin yalnız biri",not probe([gen],extra=other,ps=[target,other])["signal"])
    yay=form("yay",GEN)
    broadcast=form("yayın")
    ys=[yay,form("yay",SECOND),form("yay","TAM_IMP","AGR_2_PLUR",start="VERB",end="VERB"),broadcast]
    access=form("erişim",GEN)
    er=key(["er","VERB",[["VN_IS","NOUN"],["POSS_1_SING","-"],[GEN,"-"]],"NOUN"])
    es=[er,access,form("erişim",SECOND)]
    check("Yayın yalnız yay yolunda",probe(ys)["paths"]==[yay])
    check("Yayın kökü taşınamaz",not probe(ys)["signal"] and probe(ys)["other_identity"])
    check("Erişimin iki özgün kökü",set(probe(es)["paths"])=={access,er})
    check("Erişimin türleri birleştirilmez",not probe(es)["signal"])
    check("Aday sırası etkisiz",probe(es)==probe(es[::-1]))
    def status(k,keys,state="multiple"):
        return check_owner(dict(address="a/1",gold_key=k,status=state),describe(keys)["paths"],describe(keys)["rivals"])
    check("Yayın kaynak karşılaştırması",status(broadcast,ys)=="başka kök veya tür")
    check("Erişimin kaynağı var",status(access,es)=="tam ilgi yolu")
    check("Özgün ad anahtarı",status(noun,[noun,gen])=="aynı kök ve tür, farklı çekim")
    check("Eksik kaynak adayı",status(gen,[],"path_gap")=="kaynak yolu eksik")
    check("Sınır sorunu",status(None,[],"split")=="sınır veya etiket")
    check("Tamlayan yok",check_owner(None,[],[])=="sol komşu yok")
    check("Eski ikinci tekil korunur",combine(SECOND,THIRD)["person"]==SECOND)
    check("Çelişki görünür",combine(SECOND,THIRD)["conflict"])
    check("Eski üçüncü tekil korunur",combine(THIRD,"")["person"]==THIRD)
    check("Yeni işaret",combine("",THIRD)["source"]=="P517")
    check("Çekimser",not combine("","")["person"])
    examples=[dict(reference=w,signal=p,support="eş çift",owner_check="tam ilgi yolu",selector="match")
              for w,p in [(SECOND,THIRD),(THIRD,THIRD),(THIRD,""),(SECOND,"")]]
    m=measure(examples,"signal")
    check("Aynı payda",m["n"]==4 and m["decided"]==m["deferred"]==2)
    check("Sabit üçüncü tekil",m["constant_third"]==1)
    check("İkinci kaybı",m["second_total"]==2 and m["second_lost"]==1)
    check("Sol ve sağ",m["owner_exact"]==2 and m["both"]==1)
    check("Kayıtlı seçim riski",m["matched_risk"]==1)
    check("Boş seçim",measure([],"signal")["decided"]==0)
    return checks
