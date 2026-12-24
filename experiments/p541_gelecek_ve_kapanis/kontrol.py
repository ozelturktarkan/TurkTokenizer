"""Yapay sınamalar kullanıcı BASLAT.cmd ile başlattığında çalışır."""
from experiments.p521_dort_dal_uyumu.bag import parse
from experiments.p521_dort_dal_uyumu.olcum import pack,state,transition
from experiments.p540_gelecek_riski_ve_bpe.bag import context, applicable40
from .bag import ADJ, NOM, VERB, LEX, BASE, MODES, NEW, reading, inspect_word, compare
from .kaynak import difference,windows,signals
from .hazirla import PARTS, require
from .kapanis import choice,reconcile
from .rapor import pct


def tests():
    passed=[]
    def check(name,condition):
        require(condition and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return pack([root,pos,[[t,"-"] for t in tags],end or pos])
    def token(raw,*ks):
        return dict(raw=raw,keys=ks,joined=True,group=1,complete=bool(ks),word=bool(ks))
    def reading_of(k):
        return reading(parse([k])[0])
    def info(unit):
        return inspect_word(unit["raw"],parse(unit["keys"]))
    def decision(before,after,left=(),right=(),owner=False,blocked=False,mismatch=False,allow=()):
        seq=[*left,token("örnek",before,after),*right]
        f=dict(context=context(seq,len(left)),owner_match=owner,owner_mismatch=mismatch,blocked=blocked)
        return compare(seq,len(left),[before],[after],f,allow)
    def same(result,k):
        return all(result[m]==[k] for m in NEW)
    def reasons(result):
        return result["facts41"]["context"]
    p=key("yaz","VERB","PART_FUT",end="ADJ")
    t=key("yaz","VERB","TAM_FUT","AGR_3_SING")
    a=key("yaz","VERB","PART_FUT","POSS_3_SING",end="ADJ")
    n=key("yaz","VERB","PART_FUT","POSS_3_SING",end="NOUN")
    lex=key("yazacak","NOUN")
    derived=key("güç","NOUN","ACQUIRE","VOICE_CAUS","PART_FUT",end="ADJ")
    head=token("konum",key("konum","NOUN"))
    headcase=token("bölümü",key("bölüm","NOUN","CASE_ACC"))
    day=token("günler",key("gün","NOUN","NUMBER_PL"),key("günle","VERB","TAM_AOR","AGR_3_SING"))
    ambiguous=token("süren",key("sür","VERB","PART_PRES",end="ADJ"),key("sür","VERB","TAM_AOR","AGR_3_SING"))
    pron=token("senin",key("se","NOUN","POSS_2_SING","CASE_GEN"),key("sen","PRON","CASE_GEN"))
    question=token("misin",key("mi","PART","COP_PRESENT","AGR_2_SING",end="VERB"),key("mis","NOUN","CASE_GEN"))
    route=token("yolunda",key("yol","NOUN","POSS_3_SING","CASE_LOC"))
    end=token("gördü",key("gör","VERB","TAM_PAST","AGR_3_SING"))
    ask=token("merak",key("merak","NOUN"))
    aux=token("ediyorum",key("et","VERB","TAM_PROG1","AGR_1_SING"))
    wh=token("nasıl",key("nasıl","ADV"))
    conj=token("ve",key("ve","CONJ"))
    det=token("bir",key("bir","DET"))
    imp=token("et",key("et","VERB","TAM_IMP","AGR_2_SING"))
    check("K16.2",applicable40("K16.2",[p]))
    check("Çoklu kontrol",not applicable40("K16.2",[p,t]))
    check("Diğer dal",not applicable40("K04.2",[p]))
    check("Çelişki",not applicable40("K16.2",["!"]))
    check("Sıfat-fiil",reading_of(p)==ADJ)
    check("Ad kökünden niteleme",reading_of(derived)==ADJ)
    check("Adlaşmış",reading_of(n)==NOM)
    check("Yüklem",reading_of(t)==VERB)
    check("Sözlük adı",reading_of(lex)==LEX)
    check("Kök sınırı",difference(derived,p)=="kök veya başlangıç türü")
    check("Aynı ekler",difference(a,n)=="aynı ek adları, farklı tür")
    check("Farklı ekler",difference(p,t)=="ek dizisi")
    check("Özdeş",difference(t,t)=="aynı")
    check("Açık baş",info(head)["clean_head"])
    check("Açık yüklem",info(aux)["clean_verb"])
    check("Emir",not info(imp)["clean_verb"])
    check("Çoğul geniş zaman",info(day)["plural_aor"])
    check("Ad fiil",info(day)["mixed"])
    check("Çift aday başı",not info(day)["clean_head"])
    check("Çift aday yüklemi",not info(day)["clean_verb"])
    check("Sıfat-fiil adayı",info(ambiguous)["verb_modifier"] and not info(ambiguous)["clean_verb"])
    check("Zamir gölgesi",not info(pron)["clean_head"])
    check("Soru gölgesi",not info(question)["clean_head"])
    check("İlişki adı",not info(route)["clean_head"])
    indirect=decision(p,t,[wh],[ask,aux])
    check("İki dayanak",same(indirect,t) and reasons(indirect)["indirect"])
    check("Soru olmadan",same(decision(p,t,[],[ask,aux]),p))
    check("Desteksiz ad",same(decision(p,t,[wh],[head,aux]),p))
    check("Yalnız aktarım adı",same(decision(p,t,[wh],[ask]),p))
    check("Emir desteği",same(decision(p,t,[wh],[ask,imp]),p))
    check("Kesik bağ",same(decision(p,t,[wh],[ask,dict(aux,joined=False)]),p))
    check("Grup sınırı",same(decision(p,t,[wh],[ask,dict(aux,group=2)]),p))
    check("Noktalama",same(decision(p,t,[wh],[ask,token(","),aux]),p))
    check("Bağlaç sınırı",same(decision(p,t,[wh,conj],[ask,aux]),p))
    check("İzinli küme",same(decision(p,t,[wh],[ask,aux],allow=[p]),p))
    check("Kişi engeli",same(decision(p,t,[wh],[ask,aux],mismatch=True),p))
    check("Önceki engel",same(decision(p,t,[wh],[ask,aux],blocked=True),p))
    check("Aynı aday korunur",same(decision(p,p,[wh],[ask,aux]),p))
    check("Başka köke geçiş yok",same(decision(p,lex,[wh],[ask,aux]),p))
    check("Adres bağımsızlığı",decision(p,t,[wh],[dict(ask,address="x"),aux])==indirect)
    check("Soru parçacığı",same(decision(p,t,right=[question]),p))
    check("Zamir baş olmasın",same(decision(t,p,right=[pron,end]),t))
    check("İlişki başı",same(decision(t,p,right=[route,end]),t))
    check("Belirsiz çoğul",same(decision(a,n,right=[day,end],owner=True),a))
    check("Çekimli rakip ve sıfat",same(decision(a,n,right=[ambiguous,head,end],owner=True),a))
    check("Adlaşmaya bağımsız destek",decision(a,n,right=[end],owner=True)["ek41"]==[n])
    check("Kişi desteği olmadan",same(decision(a,n,right=[end]),a))
    single=reasons(decision(a,n,right=[end]))
    check("İlk yüklem ikinci kanıt olmaz",single["verb_first"] and single["later"]==[])
    double=decision(a,n,right=[end,aux])
    check("İkinci yüklem ayrı konumda",reasons(double)["later"]==[2])
    check("İki yüklem yalnız geniş koşulda",double["dar41"]==double["ek41"]==[a] and double["genis41"]==[n])
    check("Bağlaç ötesine geçilmez",same(decision(a,n,right=[end,conj,aux]),a))
    two=token("alınır",key("al","VERB","VOICE_PASS","TAM_AOR","AGR_3_SING"),
              key("alın","VERB","TAM_AOR","AGR_3_SING"))
    check("İki fiil adayı tek konum",len(info(two)["verbs"])==2 and same(decision(a,n,right=[two]),a))
    check("Baş sonrası yüklem yok",same(decision(t,p,right=[det,head]),t))
    obj=decision(t,p,left=[headcase],right=[det,head,end])
    check("Nesne ve belirleyici",obj["ek41"]==[p] and obj["dar41"]==[t])
    check("Belirleyicili başı izleyen yüklem",reasons(obj)["head_distance"]==2 and reasons(obj)["later"]==[3])
    wide=decision(t,p,right=[head,end])
    check("Geniş kanıt",wide["ek41"]==[t] and wide["genis41"]==[p])
    check("Sıra",info(day)==info(dict(day,keys=tuple(reversed(day["keys"])))))
    check("Kapsam dışı payda",pct(0,0)=="—")
    ref=dict(status="multiple",gold_key=p,selector="match")
    check("Tam eşleşme",state([p],ref)=="doğru")
    check("Eksik aday",state([t],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Kayıp",transition([p],[t],ref)["lost"]==1)
    check("Yeni uyuşmazlık",transition([a],[n],ref)["wrong_again"]==1)
    def sample(a,group,hit,tier):
        return dict(address=a,context="tek",group=group,reference=p,old_tier=tier,**{k+"_hit":hit for k in MODES})
    rows=[sample("a",PARTS[0],1,3),sample("b",PARTS[0],0,3),sample("c","karşılaştırma",1,0)]
    blocks=windows(rows[:2])
    check("Tekrarlı pencere",len(blocks)==1 and blocks[0][BASE]==0.5)
    check("Pencere sıra bağımsız",windows(rows[1::-1])[0][BASE]==0.5)
    cost=signals(rows)
    check("Erteleme paydası",cost[0]["n"]==3 and cost[0]["kept"]==3)
    check("İki erteleme",cost[1]["held_correct"]==cost[1]["held_wrong"]==1 and cost[1]["kept"]==1)
    check("Tümü ertelenebilir",any(z["agreement_pct"] is None for z in cost))
    check("Kalan koruma",cost[1]["protected_kept"]==1)
    check("Sabit payda",cost[1]["fixed_pct"]==33.3333)
    ok=dict(clean_gain=True,outside_changed=0,retained=6981)
    check("Kapanış önerisi",choice(ok)=="ek41")
    check("Kayıpsızlık",choice(dict(ok,retained=6980))==BASE)
    check("Yan etki",choice(dict(ok,outside_changed=1))==BASE)
    check("Eşitlikte P539",choice(dict(ok,clean_gain=False))==BASE)
    earlier={i:dict(branch="K16.2",E_state=x) for i,x in enumerate(("doğru","yanlış","çoklu","çoklu"))}
    latest={i:dict(ek41_state=x) for i,x in enumerate(("yanlış","doğru","doğru","yanlış"))}
    _,change=reconcile(earlier,latest,"ek41")
    check("Geçiş kaybı",change["lost"]==1 and change["retained"]==0)
    check("Çokludan tek doğru",change["from_multi"]==change["from_wrong"]==1)
    check("Çokludan yanlış",change["multi_to_wrong"]==1 and change["wrong"]==2)
    return passed
