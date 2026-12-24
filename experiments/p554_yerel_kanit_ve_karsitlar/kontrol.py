"""Başlatıcıya bağlı yapay sınamalar. Gerçek hedefler sınama sabiti değildir."""
import json
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import require
from .bag import Word,path,pairs,inspect,choose,physical,simple,common_inflection,separate_gap,future_objects
from experiments.p552_takdirde_bag_ve_tur.baglanti import score,type_counts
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
    def decide(base,right,extra=(),left=()):
        return choose(base,inspect(left,right,[n,a,other,*extra]),left,right)
    def nom(raw,stem,*tags):
        return w(raw,key(stem,"NOUN",*tags))
    def num(raw,*others):
        return w(raw,key(raw,"NUM"),*others)
    def verb(stem):
        return key(stem,"VERB","TAM_PAST","AGR_3_SING")
    cond=w("takdirde",key("takdir","NOUN","CASE_LOC"),key("takdirde","ADP"))
    comma=w(",")
    end=w(".")
    dash=w("-")
    plain=w("geldi",verb("gel"))
    unit=nom("kitap","kitap")
    def alt(stem,person="AGR_3_PLUR",tense="TAM_EVID"):
        return key(stem,"VERB",tense,person)
    cause=key("duy","VERB",("VOICE_CAUS","VERB"),"TAM_EVID","AGR_3_PLUR")
    short=alt("duyur")
    derived=key("duyur","VERB",("PART_MIS","ADJ"),("A_MAKE","VERB"),"TAM_AOR","AGR_3_SING")
    multi=w("duyurmuşlar",short,cause,derived)
    ob=nom("haberi","haber","CASE_ACC")
    con=w("da",key("da","CONJ"))
    future=w("yazacağını",key("yaz","VERB",("PART_FUT","NOUN"),"POSS_3_SING","CASE_ACC",end="NOUN"))
    double=[cond,ob,future,con,multi,end]
    check("İki doğrudan çekim",len(simple(multi))==2)
    check("Çekim ortaklığı",common_inflection(multi))
    check("Sıradan bağımsız",common_inflection(w("örnek",derived,cause,short)))
    check("Tek kök",not common_inflection(w("örnek",short,derived)))
    check("Farklı kişi",not common_inflection(w("örnek",cause,alt("duyur","AGR_1_SING"))))
    check("Farklı kip",not common_inflection(w("örnek",cause,alt("duyur",tense="TAM_PAST"))))
    check("Çatı bağı yok",not common_inflection(w("örnek",alt("oku"),alt("yaz"))))
    check("Yalnız yeniden türemiş rakip",not common_inflection(w("örnek",cause,derived)))
    check("Üçüncü kök",not common_inflection(w("örnek",cause,short,alt("başka"))))
    check("Aynı yolda gelecek ve iyelik",len(future_objects(future))==1)
    check("Farklı adaylar birleşmez",not future_objects(w("örnek",n,key("al","VERB",("PART_FUT","NOUN"),
         "CASE_ACC",end="NOUN"))))
    check("Dış hâl yok",not future_objects(w("örnek",key("al","VERB",("PART_FUT","NOUN"),"POSS_3_SING",end="NOUN"))))
    check("Eksik aday araması",not future_objects(Word(future.raw,future.paths,False)))
    check("Aradaki sıfır türetim",not future_objects(w("örnek",key("al","VERB",("PART_FUT","ADJ"),
         ("ZERO_NOUN","NOUN"),"POSS_3_SING","CASE_ACC",end="NOUN"))))
    r=decide(a,double)
    check("Birleşik kanıt",r["base"]==a and r["selected"]==n and r["extra"])
    check("İlk doğru",decide(n,double)["selected"]==n)
    check("İki giriş aynı dayanak",r["proof"]==decide(n,double)["proof"])
    check("Yükleme dokunma",r["scope"]==r["previous_scope"] and r["scope"]["outer"]==5)
    check("Bağlaçsız kısa bağ",decide(a,[cond,ob,future,multi,end])["extra"])
    check("Bağlaç rakibi",not decide(a,[cond,ob,future,w("ve",key("ve","CONJ")),multi,end])["extra"])
    check("Yalnız yazım",not decide(a,[cond,ob,future,w("da",key("da","NOUN")),multi,end])["extra"])
    check("Belirtme eksik",not decide(a,[cond,unit,future,con,multi,end])["extra"])
    check("Son sınır eksik",not decide(a,double[:-1])["extra"])
    check("Rakip kök",not decide(a,double,[key("ad","NOUN","CASE_GEN")])["extra"])
    check("Bilinmeyen ek",not decide(a,[cond,w("Örnek"),ob,future,multi,end])["extra"])
    check("Çift tire korunur",decide(a,[cond,dash,ob,future,multi,end],left=[dash])["selected"]==a)
    check("Niteleme korunur",not decide(a,[unit,ob,future,con,multi,end])["extra"])
    check("Eksiltili soru",decide(a,[cond,unit,future,w("?")])["selected"]==a)
    check("Çift dışında",decide(other,double)["selected"]==other)
    title=w("Kuzey",key("kuzey","PROPN"))
    gap=w("Örnekk")
    head=nom("Birliği","birlik","POSS_3_SING")
    post=w("ile",key("ile","ADP"))
    owner=nom("projesinin","proje","POSS_3_SING","CASE_GEN")
    part=w("belirten",key("belirt","VERB",("PART_AN","ADJ"),end="ADJ"))
    book=nom("kitabı","kitap","CASE_ACC")
    quickly=nom("özenle","özen","CASE_INS")
    tail=[cond,title,gap,head,post,owner,future,part,book,quickly,plain,end]
    check("Özel ad içi boşluk",separate_gap(tail,6,10,[2]))
    check("İki boşluk",not separate_gap(tail,6,10,[2,4]))
    check("Boşluk yok",not separate_gap(tail,6,10,[]))
    def changed(i,v):
        sample=list(tail)
        sample[i]=v
        return sample
    check("Küçük harfli eksik",not separate_gap(changed(2,w("örnekk")),6,10,[2]))
    check("Özel ad desteği eksik",not separate_gap(changed(1,unit),6,10,[2]))
    check("Ad başında iyelik eksik",not separate_gap(changed(3,nom("Birlik","birlik")),6,10,[2]))
    check("İlgi durumu eksik",not separate_gap(changed(5,unit),6,10,[2]))
    check("Aradaki ilgeç eksik",not separate_gap(changed(4,con),6,10,[2]))
    check("Sıfat-fiil bağlantısı eksik",not separate_gap(changed(7,unit),6,10,[2]))
    check("Nesne hâli eksik",not separate_gap(changed(8,unit),6,10,[2]))
    check("Serbest aralık geçilmez",not separate_gap(changed(9,unit),6,10,[2]))
    g=decide(a,tail)
    check("Yerel kanıta izin",g["extra"] and g["selected"]==n and g["base"]==a)
    check("Eksik izini sakla",g["proof"]["unknown"]==[3] and g["scope"]["uncertain"])
    check("İç ve dış yargı sabit",g["scope"]["local"]==7 and g["scope"]["outer"]==11 and g["scope"]==g["previous_scope"])
    check("Eksik arama boş sözcük sayılmaz",not decide(a,changed(2,Word("Örnek",(),False)))["extra"])
    check("Hedefe bitişik boşluk",not decide(a,changed(5,w("Boş")))["extra"])
    check("Önceki açık koşul",decide(a,[cond,comma,plain,end])["selected"]==n)
    check("Konum ve yol",score(2,["x"],"s/2","geldi","x",{2:"s/2"},["o","geldi"])[2:]==(True,True))
    check("Aynı yüzey farklı konum",not score(2,["x"],"s/1","geldi","x",{2:"s/2"},["geldi","geldi"])[2])
    check("Konum doğru yol eksik",score(1,["y"],"s/1","geldi","x",{1:"s/1"},["geldi"])[2:]==(True,False))
    check("Boş yüklem eşleşme değildir",not score(0,[],"","","",{},[])[2])
    sample=dict(first=n,later=a,base=n,base_retry=a,selected=n,retry=a,gold=n,ids_before="[3]",ids_after="[3]")
    check("Koruma ve geri kazanma ayrı",type_counts([sample])["first_kept"]==1 and type_counts([sample])["retry_recovered"]==0)
    check("Aynı tür farklı kök",type_counts([dict(sample,selected=other)])["first_type"]==1 and
          type_counts([dict(sample,selected=other)])["first_kept"]==0)
    check("Fiziksel tekillik",physical(n,a,[1],{a:[[2]]})==(a,[2],False))
    check("Fiziksel erteleme",physical(n,a,[1],{a:[[1],[2]]})==(n,[1],True))
    check("Aynı dizi iki tür",physical(n,a,[1],{a:[[1]]})==(a,[1],False))
    changes=stats([dict(first=n,P553=a,broad=a,selected=n,gold=n),
                   dict(first=a,P553=a,broad=n,selected=n,gold=a)])
    check("Net sıfırken kayıp",changes["net"]==0 and changes["loss"]==changes["restored"]==1)
    check("Önceki eşleşme korunmadı",changes["exact"]==0)
    check("Boş grup",stats([])["n"]==0)
    return passed
