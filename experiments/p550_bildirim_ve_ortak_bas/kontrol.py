"""Başlatıcıya bağlı yapay sınamalar. Gerçek hedefler sınama sabiti değildir."""
import json
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import require
from .bag import Word,path,pairs,pair_for,inspect,choose,physical,modal_report,plural_rival,bridge,shared
from .olcum import stats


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
    def decide(base,right,extra=()):
        return choose(base,inspect([],right,[n,a,other,*extra]),right)
    def nom(raw,stem,*tags):
        return w(raw,key(stem,"NOUN",*tags))
    report=w("bildirildi",key("bildir","VERB",("VOICE_PASS","VERB"),"TAM_PAST","AGR_3_SING"))
    modal=w("bildirilebilir",key("bildir","VERB",("VOICE_PASS","VERB"),"ABILITY","TAM_AOR","AGR_3_SING"))
    plain=w("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    comma=w(",")
    conj=w("ve")
    cond=nom("takdirde","takdir","CASE_LOC")
    second=w("gördüğü",dik("NOUN","gör"),dik("ADJ","gör"))
    loc=nom("yönünde","yön","POSS_3_SING","CASE_LOC")
    heads=nom("haberler","haber","NUMBER_PL")
    check("Çift dışı",decide(other,[modal])["selected"]==other)
    check("Üçüncü yol",pair_for(other,pool) is None)
    check("Edilgen ve yeterlik",modal_report(modal) and decide(a,[modal])["selected"]==n)
    check("Edilgen tek başına",decide(a,[report])["selected"]==a)
    check("Geniş bildirim",decide(a,[report])["broad"]==n)
    check("Ayrı fiil yolları",not modal_report(w("deneme",key("bildir","VERB",("VOICE_PASS","VERB"),"TAM_PAST","AGR_3_SING"),
        key("gel","VERB","ABILITY","TAM_AOR","AGR_3_SING"))))
    check("İlgi rakibi",decide(a,[modal],[key("ad","NOUN","CASE_GEN")])["selected"]==a)
    check("Eksik yüklem",decide(a,[Word(modal.raw,modal.paths,False)])["selected"]==a)
    check("Bildirim adı",decide(a,[loc,heads])["selected"]==n)
    check("Eksik iyelik",decide(a,[nom("yönünde","yön","CASE_LOC"),heads])["selected"]==a)
    check("Koşul ve ana yargı",decide(a,[cond,comma,plain])["selected"]==n)
    check("Virgülsüz koşul",decide(a,[cond,plain])["selected"]==a)
    check("Koşulda eksik çekim",decide(a,[cond,comma,heads])["selected"]==a)
    check("Koşulda ikinci sınır",decide(a,[cond,comma,w("."),plain])["selected"]==a)
    check("Koşul farklı kök",decide(a,[nom("takdirde","örnek","CASE_LOC"),comma,plain])["selected"]==a)
    reader=w("yazar",key("yazar","NOUN"),key("yaz","VERB","TAM_AOR","AGR_3_SING"))
    owner=nom("grubu","grup","POSS_3_SING")
    part=w("gelen",key("gel","VERB",("PART_AN","ADJ"),end="ADJ"),key("gel","VERB","TAM_IMP","AGR_2_SING"))
    bare=nom("kişi","kişi")
    check("Ad tamlaması ile geçiş",bool(bridge(reader,owner)))
    check("Karşılıksız ad geçilmez",not bridge(reader,bare))
    check("Niteleyici ile geçiş",bool(bridge(part,bare)))
    check("Eksik bağlamdan geçilmez",not bridge(reader,Word(owner.raw,owner.paths,False)))
    trail=[conj,reader,owner,part,bare,second,loc,heads]
    result=decide(a,trail)
    check("Ortak bildirim",result["selected"]==n and result["evidence"]["group"]=="ortak bildirim")
    check("Geçilen rakipler",len(result["evidence"]["via"])==4)
    check("Kesin yüklemi aşma",decide(a,[conj,plain,second,loc,heads])["selected"]==a)
    check("Kişi uyuşmazlığı",decide(a,[conj,w("gördüğüm",dik("NOUN","gör","POSS_1_SING")),loc,heads])["selected"]==a)
    check("Ortak ad",decide(n,[w("ya"),w("da"),second,bare])["broad"]==a)
    check("Ortak ad değişime zorlamaz",decide(n,[conj,second,bare])["selected"]==n)
    check("Bağlı bildirimin yeterliği",decide(a,[conj,second,modal])["selected"]==n)
    check("Bağlı bildirim kanıtı zayıf",decide(a,[conj,second,report])["selected"]==a)
    check("İkinci sınır",decide(a,[conj,comma,second,loc,heads])["selected"]==a)
    plural=w("renkler",key("renk","NOUN","NUMBER_PL"),
        key("renk","NOUN",("MAKE","VERB"),"TAM_AOR","AGR_3_SING",end="VERB"))
    dat=w("gördüklerine",key("gör","VERB",("PART_DIK","NOUN"),"NUMBER_PL","POSS_3_SING","CASE_DAT",end="NOUN"))
    check("Çoğul ve türemiş fiil",plural_rival(plural))
    check("Yalın çoğul tek başına",not plural_rival(heads))
    check("Yalnız çoğul kanıtı",decide(n,[plural])["selected"]==n and decide(n,[plural])["broad"]==a)
    check("Koşut iyelik ve ayrı yüklem",decide(n,[plural,comma,dat,plain])["selected"]==a)
    check("Koşutlukta yüklem yok",decide(n,[plural,comma,dat])["selected"]==n)
    check("Yönelme tek başına",decide(n,[plural,comma,nom("eve","ev","CASE_DAT"),plain])["selected"]==n)
    check("Yönelme ile iyelik ayrı",decide(n,[plural,comma,w("iki",dik("NOUN"),key("ev","NOUN","CASE_DAT")),plain])["selected"]==n)
    check("Yer başı",decide(a,[nom("evde","ev","CASE_LOC")])["evidence"]["group"]=="yer başı")
    check("Alıntı",decide(a,[w("“"),w("Deneme"),w("”")])["evidence"]["group"]=="alıntı")
    check("Sağ sınır",decide(a,[])["selected"]==a)
    check("Fiziksel tekillik",physical(n,a,[1],{a:[[2]]})==(a,[2],False))
    check("Fiziksel erteleme",physical(n,a,[1],{a:[[1],[2]]})==(n,[1],True))
    check("Aynı dizi iki tür",physical(n,a,[1],{a:[[1]]})==(a,[1],False))
    changes=stats([dict(first=n,P549=a,broad=a,selected=n,gold=n),
                   dict(first=a,P549=a,broad=n,selected=n,gold=a)])
    check("Net sıfırken kayıp",changes["net"]==0 and changes["loss"]==changes["restored"]==1)
    check("Önceki eşleşme korunmadı",changes["exact"]==0)
    check("Boş grup",stats([])["n"]==0)
    return passed
