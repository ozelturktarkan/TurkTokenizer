"""Yalnız BASLAT.cmd ile sınanır. P555'in kayıtlı denetimleri de başlatıcıya bağlıdır."""
import json
from experiments.p555_soru_parcacigi_ve_yuklem.kontrol import checks as previous_checks
from .hazirla import require
from .bag import Word,path,FORMS,PATTERN,lower,marker_keys,boundary,family,persons,agree,vote,combine,analyze
from .olcek import score,breakdown,link_status,COHORTS


def checks():
    passed=["P555 · "+v for v in previous_checks()]
    def check(name,value):
        require(name not in passed and value,name)
        passed.append(name)
    def key(root,pos,*chain,end=None):
        return json.dumps([root,pos,[v if isinstance(v,tuple) else (v,"-")for v in chain],end or pos],
                          ensure_ascii=False,separators=(",",":"))
    def word(raw,*seq):
        return Word(raw,tuple(path(k)for k in seq))
    def obj(end,person="POSS_3_SING",tag="PART_DIK"):
        return key("yaz","VERB",(tag,end),person,end=end)
    noun,adj=obj("NOUN"),obj("ADJ")
    item=word("yazdığı",noun,adj)
    tak=word("takdirde",key("takdir","NOUN","CASE_LOC"),key("takdirde","ADP"))
    hal=word("hâlinde",key("hâl","NOUN","POSS_3_SING","CASE_LOC"))
    flat=word("halinde",key("hal","NOUN","POSS_3_SING","CASE_LOC"))
    dur=word("durumunda",key("durum","NOUN","POSS_3_SING","CASE_LOC"))
    comma,dash,end=word(","),word("-"),word(".")
    v=key("gel","VERB","TAM_PAST","AGR_3_SING")
    verb=word("geldi",v)
    check("Yazım aileleri",tuple(PATTERN.findall(lower("TAKDİRDE, HÂLİNDE halinde DURUMUNDA.")))==FORMS)
    check("Sözcük içinde arama yok",not PATTERN.search(lower("durumundayım takdirdeki halinde1")) )
    check("Birleşen düzeltme işareti",lower("ha\u0302linde")=="hâlinde")
    check("İki takdirde yolu",len(marker_keys(tak))==2)
    check("İki hâl yazımı",len(marker_keys(hal))==len(marker_keys(flat))==1)
    check("Durum yolu",bool(marker_keys(dur)))
    check("İki farklı adaydan ek alınmaz",not marker_keys(word("durumunda",key("durum","NOUN","CASE_LOC"),
         key("durum","NOUN","POSS_3_SING"))))
    check("Arama eksikse işaret yok",not marker_keys(Word(hal.raw,hal.paths,False)))
    check("Yalnız yazım yetmez",not marker_keys(word("hâlinde",key("yer","NOUN","POSS_3_SING","CASE_LOC"))))
    check("Yerel virgül",boundary((),(tak,comma,verb))=="virgül")
    check("Çift tire",boundary((dash,),(dur,dash,verb))=="çift tire")
    check("Tire eksik",boundary((),(dur,dash,verb))=="tek tire")
    check("Belirsiz sınır",boundary((),(hal,end))=="diğer sınır")
    check("Sonda",boundary((),(tak,))=="son")
    check("Noktalamasız",boundary((),(flat,verb))=="noktalamasız")
    check("İyelikli sıfat-fiil",family(path(adj))=="PART_DIK")
    check("Eylem adı ayrı",family(path(obj("NOUN",tag="VN_MA")))=="VN_MA")
    check("Gelecek ayrı",family(path(obj("ADJ",tag="PART_FUT")))=="PART_FUT")
    check("İyelik tek başına yetmez",not family(path(key("ev","NOUN","POSS_3_SING"))))
    check("Tekil değişken",vote(["POSS_3_SING"])=="NOUN")
    check("Birinci kişi hipotezi",vote(["POSS_1_SING"])=="ADJ")
    check("Çoğul hipotezi",vote(["POSS_3_PLUR"])=="ADJ")
    check("Görülmemiş kişiye oy yok",not vote(["POSS_2_SING"]))
    check("Çoklu kişi",not vote(["POSS_1_SING","POSS_3_SING"]))
    check("Çoklu çekim",agree("POSS_1_SING",["AGR_3_SING","AGR_1_SING"])=="çoklu")
    check("Ayrı özneler",agree("POSS_1_SING",["AGR_3_SING"])=="farklı")
    check("Eksilti",agree("POSS_1_SING",[])=="yok")
    check("Kişi eşitliği",agree("POSS_1_SING",["AGR_1_SING"])=="aynı")
    s=dict(outer=3,local=3,boundary="virgül",bridges=0,uncertain=False,outer_keys=[v])
    check("Parçacık önceliği",persons(s,dict(linked=True,person="AGR_2_SING"))==["AGR_2_SING"])
    check("Doğrudan çekim",persons(s,dict(linked=False))==["AGR_3_SING"])
    def trial(scope=s,**kw):
        args=dict(only="ADJ",marked=True,edge="virgül",scope=scope,agreement="aynı",guard=False,
                  unique=True,base_n="NOUN",base_a="ADJ")
        args.update(kw)
        return combine(**args)[0]
    check("Birleşik kanıt",trial()=="ADJ")
    check("Ortak kararı koru",trial(base_a="NOUN")=="NOUN")
    check("Birleşik kolda aday sayısı",not trial(unique=False))
    check("Rakip kök",not trial(guard=True))
    check("Yüklem yok",not trial(dict(s,outer=0)))
    check("Öbek sınırı uyuşmuyor",not trial(edge="tek tire"))
    check("İşaret doğrulanmadı",not trial(marked=False))
    check("Geçiş eksik",not trial(dict(s,uncertain=True)))
    check("Ara sınır geçilmez",not trial(dict(s,bridges=1)))
    check("Kişi farkı karşıt tür gerektirmez",not trial(agreement="farklı"))
    check("Tek çift iki giriş",len(analyze(item,(),(tak,comma,verb,end))["trials"])==1)
    check("Eşleşmeyen çekim",not analyze(word("örnek",noun,obj("ADJ","POSS_1_SING")),(),
         (dur,verb,end))["trials"])
    check("Eksik aramadan çift çıkmaz",not analyze(Word("örnek",item.paths,False),(),(hal,verb,end))["trials"])
    check("Yerel kaynak yok",link_status(None,{})=="yok")
    check("Bağ anahtarı",link_status(dict(address="a",raw="x",keys=[v]),{"a":dict(raw="x",gold_key=v)})=="uyum")
    def sample(g):
        return dict(cohort=COHORTS[1],person="POSS_1_SING",spelling="takdirde",edge="virgül",agreement="aynı",
           address=g,document="d",outer="geldi",outer_ref="uyum",gold_type=g,base_n="NOUN",base_a="ADJ",
           only="ADJ",combined="")
    data=[sample("NOUN"),sample("ADJ")]
    check("İlk doğruyu koruma",score(data,"base")["kept"]==2)
    check("İki yön ayrı",score(data,"combined")["recovered"]==0 and score(data,"combined")["deferred"]==2)
    check("Net sıfır kaybı gizlemez",score(data,"only")["loss"]==score(data,"only")["recovered"]==1)
    check("Aynı kişide iki tür",any(w["mixed"]for w in breakdown([],data)[2]))
    check("Boş grubun paydası",score([],"combined")["n"]==0)
    return passed
