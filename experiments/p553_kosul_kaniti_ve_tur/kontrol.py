"""Başlatıcıya bağlı yapay sınamalar. Gerçek hedefler sınama sabiti değildir."""
import json
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import require
from .bag import Word,path,pairs,inspect,choose,physical,object_clause,object_support,replacement,bridge_end
from experiments.p552_takdirde_bag_ve_tur.baglanti import score,type_counts
from .olcum import stats
from .baglanti import arms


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
    direction=nom("eve","ev","CASE_DAT")
    det=w("bir",key("bir","DET"),key("bir","NUM"))
    past=w("aldı",key("aldı","NOUN"),verb("al"))
    action=w("almasını",key("al","VERB",("VN_MA","NOUN"),"POSS_3_SING","CASE_ACC",end="NOUN"))
    future=w("geleceğini",key("gel","VERB",("PART_FUT","NOUN"),"POSS_3_SING","CASE_ACC",end="NOUN"))
    adj=w("hazır",key("hazır","ADJ"))
    aux=w("olacak",key("ol","VERB","TAM_FUT","AGR_3_SING"))
    opt=key("dene","VERB","TAM_OPT","AGR_3_SING")
    mixed=w("diler",key("diler","NOUN"),key("dile","VERB","TAM_AOR","AGR_3_SING"))
    check("Adlaşmış nesne",object_clause(action))
    check("İyelikli gelecek nesnesi",object_clause(future))
    check("İyelik ve belirtme ayrı",not object_clause(w("örnek",n,key("ev","NOUN","CASE_ACC"))))
    check("Sade ad nesne yan cümlesi değil",not object_clause(nom("evi","ev","CASE_ACC")))
    check("Eksik nesne araması",not object_clause(Word(action.raw,action.paths,False)))
    check("Belirleyicili nesne",bool(object_support([cond,det,unit,past,end],3)))
    check("Belirleyici eksik",not object_support([cond,unit,past,end],2))
    check("Belirtme nesnesi",bool(object_support([cond,action,mixed,end],2)))
    check("Noktalama yok",not object_support([cond,action,mixed],2))
    check("İç virgül sonu",not object_support([cond,action,mixed,comma],2))
    check("İstek kipi rakip",not object_support([cond,action,w("dene",key("dene","NOUN"),opt),end],2))
    check("Özel ad rakibi",not object_support([cond,action,w("test",key("test","PROPN"),verb("al")),end],2))
    many=w("denedi",key("denedi","NOUN"),verb("dene"),verb("de"))
    check("İki çekimli yol",not object_support([cond,action,many,end],2))
    conj=w("diler",key("diler","NOUN"),key("diler","CONJ"),verb("dile"))
    check("Yinelenen bağlaç",not object_support([cond,conj,action,conj,end],3))
    check("Ad ve fiil kararı",decide(a,[cond,det,unit,past,end])["scope"]["outer"]==4)
    check("Nesneden yükleme",decide(a,[cond,action,mixed,end])["scope"]["outer"]==3)
    check("Yerel fiilimsi korunur",decide(a,[cond,action,mixed,end])["scope"]["local"]==2)
    check("Yalın ad tek başına yetmez",not decide(a,[cond,unit,past,end])["scope"]["outer"])
    inf=w("okumak",key("oku","VERB",("INF_MAK","NOUN"),end="NOUN"))
    dat=w("kalmaya",key("kal","VERB",("VN_MA","NOUN"),"CASE_DAT",end="NOUN"),opt)
    mid=w("yerine",key("yer","NOUN","POSS_3_SING","CASE_DAT"),key("yerine","ADV"),opt)
    cop=w("istekliydi",key("istek","NOUN",("WITH","ADJ"),("COP_PAST","VERB"),"AGR_3_SING",end="VERB"))
    trail=[cond,comma,inf,mid,comma,dat,cop,end]
    check("Mastar ardından zarf",replacement(mid,inf))
    check("Sıradan ad öncesi",not replacement(mid,unit))
    check("Eksik mastar",not replacement(mid,Word(inf.raw,inf.paths,False)))
    check("Zarf desteği yok",not replacement(w("yöne",key("yön","NOUN","POSS_3_SING","CASE_DAT"),opt),inf))
    check("Kişi ve hâl farklı yollarda",not replacement(w("örnek",key("yer","NOUN","POSS_3_SING"),
                     key("yer","NOUN","CASE_DAT"),key("yerine","ADV"),opt),inf))
    check("Ara öbek sonrası ek fiil",bool(bridge_end(trail,3)))
    check("Noktayı geçme",not bridge_end([cond,comma,inf,mid,comma,end,cop,end],3))
    check("İlk bağımsız fiili geçme",not bridge_end([cond,comma,inf,mid,comma,plain,cop,end],3))
    check("Virgül yoksa geçiş yok",not bridge_end([cond,comma,inf,mid,dat,cop,end],3))
    fixed=decide(a,trail)
    check("İki bağ birlikte",fixed["scope"]["outer"]==fixed["scope"]["local"]==7)
    check("Önceki iz değişmez",fixed["previous_scope"]["outer"]==0 and not fixed["link"]["offset"])
    check("Bağ ve tür kolları farklı",fixed["only_type"]==a and fixed["only_link"]==fixed["selected"]==n)
    direct=[cond,direction,plain,end]
    res=decide(a,direct)
    check("Virgülsüz ek kanıt",res["selected"]==n and res["base"]==a)
    check("Tek tür kolu",res["only_type"]==n and res["only_link"]==a)
    check("İlk ad aynı",decide(n,direct)["selected"]==n)
    check("Aynı kararda aynı yüklem",decide(n,direct)["scope"]==res["scope"])
    check("Çekimli ad olmadan",decide(a,[cond,unit,plain,end])["selected"]==a)
    check("Yüklem tek başına yetmez",decide(a,[cond,plain,end])["selected"]==a)
    check("Belirleyici ve ad",decide(a,[cond,det,unit,plain,end])["selected"]==n)
    check("Sıfat ve yardımcı fiil",decide(a,[cond,adj,aux,end])["selected"]==n)
    check("Eksiltili soru",decide(a,[cond,action,w("?")])["selected"]==a)
    check("Kök rakibi",decide(a,direct,[key("ad","NOUN","CASE_GEN")])["selected"]==a)
    check("Eksik bağlam",decide(a,[cond,w("deneme"),direction,plain,end])["selected"]==a)
    check("Çift tireli niteleme",decide(a,[cond,dash,direction,plain,end],left=[dash])["selected"]==a)
    check("Tek tire",decide(a,[cond,dash,direction,plain,end])["selected"]==a)
    check("İlgeç yolu koşulu",decide(a,[nom("takdirde","takdir","CASE_LOC"),direction,plain,end])["selected"]==a)
    check("Yalnız ilgeç",decide(a,[w("takdirde",key("takdirde","ADP")),direction,plain,end])["selected"]==a)
    check("Önceki virgül korunur",decide(a,[cond,comma,plain,end])["selected"]==n)
    check("Bağımsız sınır",decide(a,[cond,direction,end,plain])["selected"]==a)
    check("Çift dışı",decide(other,direct)["selected"]==other)
    check("Başka bağlam",decide(a,[direction,plain,end])["scope"] is None)
    pln,pla=dik("NOUN",poss="POSS_3_PLUR"),dik("ADJ",poss="POSS_3_PLUR")
    r=[cond,dash,direction,plain,end]
    check("Çoğul ara söz",choose(pla,inspect([dash],r,[pln,pla]),[dash],r)["selected"]==pla)
    check("İki destek birlikte",decide(a,[cond,action,mixed,end])["selected"]==n)
    check("Eski bağla tür kolu",decide(a,[cond,action,mixed,end])["only_type"]==a)
    check("Boş alt grup",arms([])["n"]==0)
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
    changes=stats([dict(first=n,P552=a,broad=a,selected=n,gold=n),
                   dict(first=a,P552=a,broad=n,selected=n,gold=a)])
    check("Net sıfırken kayıp",changes["net"]==0 and changes["loss"]==changes["restored"]==1)
    check("Önceki eşleşme korunmadı",changes["exact"]==0)
    check("Boş grup",stats([])["n"]==0)
    return passed
