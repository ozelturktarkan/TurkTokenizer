"""Başlatıcıya bağlı yapay sınamalar. Gerçek hedefler sınama sabiti değildir."""
import json
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import require
from .bag import Word,path,pairs,pair_for,inspect,choose,physical,trace,cardinal,predicates,numeric,unit
from .olcum import stats
from .baglanti import counts


def checks():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    from context_p21 import source_view
    ctx,bounds,by=source_view([{"raw":"Bu"},{"raw":"kitap"},{"raw":"güzel."}])
    check("Bağlam birimi",source_unit(ctx,bounds,by,1,"örnek/1") is ctx.units[bounds[1][2]])
    core=source_unit(ctx,bounds,by,2,"örnek/2")
    check("Tek çekirdek",ctx.words(core)[core.index]=="güzel")
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[s if isinstance(s,tuple)else (s,"-") for s in tags],end or pos],ensure_ascii=False)
    def dik(end,root="yaz",poss="POSS_3_SING",prefix=()):
        return key(root,"VERB",*prefix,("PART_DIK",end),poss,end=end)
    def w(raw,*keys):
        return Word(raw,tuple(path(k)for k in keys))
    n,a=dik("NOUN"),dik("ADJ")
    other=key("yazı","NOUN")
    pool=pairs([other,n,a])
    check("Tek eş çift",pool==[(n,a)])
    check("Ters sıraya dayanıklılık",pool==pairs([a,n,other]))
    check("Başka kök",not pairs([n,dik("ADJ","oku")]))
    check("Başka kişi",not pairs([n,dik("ADJ",poss="POSS_2_SING")]))
    check("Farklı çatı",not pairs([n,dik("ADJ",prefix=(("VOICE_PASS","VERB"),))]))
    check("İki ayrı çift",len(pairs([n,a,dik("NOUN","gel"),dik("ADJ","gel")]))==2)
    check("Dış hâl korunur",not pairs([n,key("yaz","VERB",("PART_DIK","ADJ"),"POSS_1_SING","CASE_ACC",end="ADJ")]))
    check("Adlaşma rakip sayılmaz",not pairs([a,key("yaz","VERB",("PART_DIK","ADJ"),("ZERO_NOUN","NOUN"),"POSS_1_SING",end="NOUN")]))
    def decide(base,right,extra=(),left=()):
        return choose(base,inspect(left,right,[n,a,other,*extra]),left,right)
    def nom(raw,stem,*tags):
        return w(raw,key(stem,"NOUN",*tags))
    def num(raw,*others):
        return w(raw,key(raw,"NUM"),*others)
    def verb(stem):
        return key(stem,"VERB","TAM_PAST","AGR_3_SING")
    cond=nom("takdirde","takdir","CASE_LOC")
    comma=w(",")
    dash=w("-")
    plain=w("geldi",verb("gel"))
    unit_name=nom("kitap","kitap")
    yedi=num("yedi",verb("ye"))
    imp=key("bin","VERB","TAM_IMP","AGR_2_SING")
    hundred=num("yüz",key("yüz","NOUN"),key("yüz","VERB","TAM_IMP","AGR_2_SING"))
    thousand=num("bin",imp)
    terms=[yedi,hundred,num("otuz"),thousand]
    check("Basamak ve birler",cardinal(["doksan","iki"]))
    check("Yüzlük ve onluk",cardinal(["üç","yüz","kırk"]))
    check("Bin başta",cardinal(["bin","yüz","on","iki"]))
    check("Azalan büyüklük",cardinal(["iki","milyon","beş","bin","altı"]))
    check("Sıfır",cardinal(["sıfır"]))
    check("Rakam ve ölçek",cardinal(["25","bin"]))
    check("Ters büyüklük",not cardinal(["iki","bin","beş","milyon"]))
    check("Yinelenen basamak",not cardinal(["bin","bin"]))
    check("İki onluk",not cardinal(["yirmi","otuz"]))
    check("İki birlik",not cardinal(["yedi","iki"]))
    check("Yüzlük sırası",not cardinal(["on","yüz"]))
    check("Aradaki sıfır",not cardinal(["yedi","sıfır"]))
    check("Boş dizi",not cardinal([]))
    check("Sayı veya geçmiş",numeric(yedi) and len(predicates(yedi))==1)
    check("Sayı veya ad veya emir",numeric(hundred) and not unit(hundred))
    check("Eksik sayı",not numeric(Word("yedi",yedi.paths,False)))
    check("Tek fiil yolunda sayı yok",not numeric(w("yedi",verb("ye"))))
    check("Rakam",numeric(w("273")))
    check("Çekimli sayı yalın sayılmaz",not numeric(w("iki",key("iki","NUM","CASE_DAT"))))
    split=w("yazdı",key("yaz","VERB","TAM_PAST"),key("yaz","VERB","AGR_3_SING"))
    check("Ayrı yollarda kip ve kişi",not predicates(split))
    check("Eksik arama",not predicates(Word(plain.raw,plain.paths,False)))
    check("Ad köklü rakip",not predicates(w("yazar",key("yaz","NOUN",("MAKE","VERB"),
                                                         "TAM_AOR","AGR_3_SING",end="VERB"))))
    check("Sıfat-fiil yüklem olmaz",not predicates(w("yazdığı",a)))
    def link(*seq):
        return trace([], [cond,comma,*seq])
    seq=[*terms,unit_name,plain]
    g=link(*seq)
    check("Miktardan sonraki yüklem",g["predicate"]==plain.raw and g["strong"])
    check("Göreli konum",g["offset"]==8 and g["spans"][0]["unit_offset"]==7)
    check("Basamakların birliği",g["spans"]==[dict(start=3,end=6,words=[v.raw for v in terms],
                                                   unit="kitap",unit_offset=7)])
    check("Üç fiil rakibi",sum(bool(s["finite_keys"])for s in g["steps"] if s["action"]=="sayı")==3)
    check("Öbek sonu eksik",not link(*terms,unit_name)["predicate"])
    check("Tek sayı ve miktar adı",link(yedi,unit_name,plain)["predicate"]==plain.raw)
    check("Sayı ve nokta",not link(*terms,w("."),plain)["predicate"])
    check("Yüklemsiz tek sayı",not link(yedi)["predicate"])
    check("Bozuk basamakta ertele",not link(yedi,num("iki"),plain)["predicate"])
    check("Belirtme ile gerçek eylem",link(nom("elmayı","elma","CASE_ACC"),yedi,w("."))["predicate"]=="yedi")
    check("Yönelme ile gerçek emir",link(nom("otobüse","otobüs","CASE_DAT"),thousand)["predicate"]=="bin")
    check("Eksik miktar adı",not link(yedi,Word("kitap",unit_name.paths,False),plain)["predicate"])
    check("Bağlaç sınırı",not link(w("ve"),plain)["predicate"])
    check("İkinci virgül",not link(unit_name,comma,plain)["predicate"])
    check("Bilinmeyen sözcük",not link(w("kitap"),plain)["predicate"])
    check("Arama penceresi",not link(*([unit_name]*11),plain)["predicate"])
    check("Sondaki uygun konum",link(*([unit_name]*10),plain)["predicate"]==plain.raw)
    check("Yarım kalan sayı",not link(*([unit_name]*10),yedi,hundred,plain)["predicate"])
    check("Ad ve fiil",not link(w("yazar",key("yazar","NOUN"),verb("yaz")),plain)["predicate"])
    check("İlk uygun fiil",link(plain,comma,w("gitti",verb("git")))["predicate"]==plain.raw)
    check("Koşul yok",not trace([],[])["predicate"])
    check("Tek tire",not trace([],[cond,dash,plain])["predicate"])
    check("Farklı tireler",not trace([w("–")],[cond,dash,plain])["predicate"])
    check("Çift tire",trace([dash],[cond,dash,plain])["offset"]==3)
    check("Çift tire tür değiştirmez",not trace([dash],[cond,dash,plain])["strong"])
    check("Virgülsüz bağ",trace([],[cond,plain])["predicate"]==plain.raw)
    check("Virgülsüz tür",decide(a,[cond,plain])["selected"]==a)
    check("Çizgili tür",decide(a,[cond,dash,plain],left=[dash])["selected"]==a)
    result=decide(a,[cond,comma,*seq])
    check("Önceki yüklem kaydı",result["prior_via"]==["yedi"])
    check("Yüklem dayanağı değişir",result["evidence"]["via"]==[plain.raw])
    check("Ad yolu korunur",result["selected"]==result["prior"]==n)
    check("Miktar tek başına yetmez",decide(a,[cond,comma,*terms,unit_name])["selected"]==a)
    check("Çift dışında kal",decide(other,[cond,comma,plain])["link"] is None)
    check("Ayrı kök engeli",decide(a,[cond,comma,plain],[key("ad","NOUN","CASE_GEN")])["selected"]==a)
    check("Koşul farklı kök",decide(a,[nom("takdirde","örnek","CASE_LOC"),comma,plain])["link"] is None)
    check("Diğer koşul",decide(a,[nom("durumunda","durum","POSS_3_SING","CASE_LOC"),comma,plain])["selected"]==n)
    check("Önceki kural korunur",decide(a,[nom("evde","ev","CASE_LOC")])["link"] is None)
    sample=dict(address="a",old_ok=False,anchor_ok=True,path_ok=False,span_ok=True,
                boundary_ok=True,link_ok=False,target_ok=True)
    check("Konum ile yol ayrımı",counts([sample])["gained"]==1 and counts([sample])["both"]==0)
    check("Metin olarak yanlış",counts([dict(sample,anchor_ok="False")])["gained"]==0)
    check("Fiziksel tekillik",physical(n,a,[1],{a:[[2]]})==(a,[2],False))
    check("Fiziksel erteleme",physical(n,a,[1],{a:[[1],[2]]})==(n,[1],True))
    check("Aynı dizi iki tür",physical(n,a,[1],{a:[[1]]})==(a,[1],False))
    changes=stats([dict(first=n,P550=a,broad=a,selected=n,gold=n),
                   dict(first=a,P550=a,broad=n,selected=n,gold=a)])
    check("Net sıfırken kayıp",changes["net"]==0 and changes["loss"]==changes["restored"]==1)
    check("Önceki eşleşme korunmadı",changes["exact"]==0)
    check("Boş grup",stats([])["n"]==0)
    return passed
