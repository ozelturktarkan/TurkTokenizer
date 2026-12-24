"""Başlatıcıya bağlı yapay sınamalar. Gerçek hedefler sınama sabiti değildir."""
import json
from experiments.p549_kok_ve_yan_cumle.tarama import source_unit
from .hazirla import require
from .bag import Word,path,pairs,inspect,choose,physical,particles,inspect_question,attach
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
    def verb(stem):
        return key(stem,"VERB","TAM_PAST","AGR_3_SING")
    cond=w("takdirde",key("takdir","NOUN","CASE_LOC"),key("takdirde","ADP"))
    comma=w(",")
    end=w(".")
    plain=w("geldi",verb("gel"))
    unit=nom("kitap","kitap")
    def particle(person="AGR_1_SING",pos="PART",cop="COP_PRESENT"):
        return key("mi",pos,(cop,"VERB"),person,end="VERB")
    def tense(tag="TAM_AOR",person="AGR_3_SING",stem="oku"):
        return key(stem,"VERB",tag,person)
    q=w("?")
    m=w("muyum",particle(),particle(pos="NOUN"))
    third=w("mu",particle("AGR_3_SING"),key("mi","NOUN"))
    second=w("musun",particle("AGR_2_SING"))
    possibility=key("oku","VERB",("ABILITY","VERB"),"TAM_AOR","AGR_3_SING")
    host=w("okuyabilir",possibility,key("oku","VERB",("PART_AOR","ADJ"),end="ADJ"))
    ob=nom("kitabı","kitap","CASE_ACC")
    seq=[cond,ob,host,m,q]
    def test(v=host,t=m,suffix=q,pre=ob):
        return decide(a,[cond,pre,v,t,suffix])["question"]
    check("Parçacık ve ad",len(particles(m))==1 and path(particles(m)[0]).pos=="PART")
    check("Yalnız ad",not particles(w("mi",particle(pos="NOUN"))))
    check("Eksik parçacık araması",not particles(Word(m.raw,m.paths,False)))
    check("Kişi ortak yolda olmalı",not particles(w("mi",key("mi","PART",("COP_PRESENT","VERB"),end="VERB"),
          particle(pos="NOUN"))))
    check("Başka ek fiil",not particles(w("mi",particle(cop="COP_PAST"))))
    check("Ayrı sözcük kökü",not particles(w("örnek",key("örnek","PART",("COP_PRESENT","VERB"),"AGR_1_SING",end="VERB"))))
    check("Birinci tekil soru",test()["linked"] and test()["person"]=="AGR_1_SING")
    check("İkinci tekil soru",test(t=second)["linked"] and test(t=second)["person"]=="AGR_2_SING")
    check("Üçüncü tekil soru",test(t=third)["linked"] and test(t=third)["person"]=="AGR_3_SING")
    check("İki farklı kişi",not test(t=w("mi",particle(),particle("AGR_2_SING")))["linked"])
    check("Yalnız yazım",not test(t=w("muyum",particle(pos="NOUN")))["linked"])
    check("Parçacık sırası",test(t=Word(m.raw,m.paths[::-1]))==test())
    check("Fiil sırası",test(v=Word(host.raw,host.paths[::-1]))==test())
    check("Gövde kişisi değişmedi",path(test()["verb"][0]).tags[-1]=="AGR_3_SING")
    check("Kişi yeri ayrı",path(test()["particle_keys"][0]).tags[-1]=="AGR_1_SING")
    check("Şimdiki zaman",test(v=w("okuyor",tense("TAM_PROG1")))["linked"])
    check("Gelecek zaman",test(v=w("okuyacak",tense("TAM_FUT")))["linked"])
    check("Öğrenilen geçmiş",test(v=w("okumuş",tense("TAM_EVID")))["linked"])
    check("Görülen geçmişte ertele",not test(v=plain)["linked"])
    check("Fiilde de kişi var",not test(v=w("okurum",tense(person="AGR_1_SING")))["linked"])
    check("İki çekimli rakip",not test(v=w("okur",tense(),tense(stem="ok")))["linked"])
    check("Ad ve çekimli fiil",not test(v=w("okur",tense(),key("okur","NOUN")))["linked"])
    check("İlgeç rakibi",not test(v=w("örnek",tense(),key("örnek","ADP")))["linked"])
    check("Eksik fiil araması",not test(v=Word(host.raw,host.paths,False))["linked"])
    check("Eksik komşu",not test(pre=w("Örnekk"))["linked"])
    check("İsim",not test(v=unit)["linked"])
    check("Sınır nokta",not test(suffix=end)["linked"])
    check("Son sınır yok",not decide(a,seq[:-1])["question"]["linked"])
    check("İşaret tam değil",not test(suffix=Word("?",(),False))["linked"])
    check("Bağlamda ara virgül",not test(pre=comma)["linked"])
    check("Soru önünde ara sözcük",not decide(a,[cond,ob,host,unit,m,q])["question"]["linked"])
    check("Soru sonrası ara sözcük",not decide(a,[cond,ob,host,m,unit,q])["question"]["linked"])
    check("Koşul dışında",not decide(a,[unit,ob,host,m,q])["question"]["linked"])
    check("Çift dışında",not decide(other,seq)["question"]["linked"])
    check("Kısa bağ",decide(a,[cond,host,m,q])["question"]["linked"])
    main=decide(a,seq)
    check("Sıfat-fiil sabit",main["selected"]==main["base"]==a)
    check("Ad sabit",decide(n,seq)["selected"]==n)
    check("Türden bağımsızlık",main["question"]==decide(n,seq)["question"])
    check("Aynı yerel eylem ve yüklem",main["scope"]["outer"]==main["scope"]["local"]==3)
    check("Soru ayrı konum",main["question"]["particle"]==4)
    check("Önceki iz saklı",not main["previous_scope"]["outer"] and main["link"]["offset"]==0)
    check("Tekrar bağlanmaz",not inspect_question(main["scope"],seq)["linked"])
    check("Açık bağı koru",decide(a,[cond,ob,plain,q])["scope"]["outer"]==3)
    check("Önceden açık koşul",decide(a,[cond,comma,plain,end])["selected"]==n)
    future=w("alacağı",key("al","VERB",("PART_FUT","NOUN"),"POSS_3_SING",end="NOUN"))
    imperative=tense("TAM_IMP","AGR_2_PLUR","iç")
    adp=key("için","ADP")
    rival=w("için",imperative,adp)
    ell=decide(a,[cond,ob,future,rival,third,q])
    risk=ell["question"]
    check("İlgeç ve emir görüldü",bool(risk["examined"] and risk["imperative"] and risk["adp"]))
    check("Emir yüklem olmaz",not risk["linked"] and not ell["scope"]["outer"])
    check("Yerel eylem kalır",ell["scope"]["local"]==3 and ell["scope"]==ell["previous_scope"])
    check("İlgeç yolunu çıkar",not test(v=w("alın",tense("TAM_IMP","AGR_2_PLUR","al")))["linked"])
    check("Emir yolunu çıkar",not test(v=w("için",adp))["linked"])
    check("Eksilti ad ve sıfat",ell["selected"]==a and decide(n,[cond,ob,future,rival,third,q])["selected"]==n)
    check("Önceki yerel eylemi silme",decide(a,[cond,future,host,m,q])["scope"]["local"]==2)
    check("Yüklem başka konumda",decide(a,[cond,future,host,m,q])["scope"]["outer"]==3)
    check("Bağ yoksa olduğu gibi bırak",attach(None,inspect_question(None,[])) is None)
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
    changes=stats([dict(first=n,P554=a,broad=a,selected=n,gold=n),
                   dict(first=a,P554=a,broad=n,selected=n,gold=a)])
    check("Net sıfırken kayıp",changes["net"]==0 and changes["loss"]==changes["restored"]==1)
    check("Önceki eşleşme korunmadı",changes["exact"]==0)
    check("Boş grup",stats([])["n"]==0)
    return passed
