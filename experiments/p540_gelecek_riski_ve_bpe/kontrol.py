"""Sadece kullanıcı BASLAT.cmd ile çalıştırdığında yürütülen sentetik kontroller."""
from .bag import (ADJ, NOM, VERB, LEX, BASE, MODES, POLICIES, applicable40, context,
                  role, related, stem, inspect_future, genitive)
from .hazirla import require
from .erteleme import pct, held, evaluate
from .olcum import state, transition, pack, cell
from experiments.p521_dort_dal_uyumu.bag import parse


def tests():
    passed=[]
    def check(name,value):
        require(value and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return pack([root,pos,[[t,"-"] for t in tags],end or pos])
    def v(k):
        return parse([k])[0]
    def u(raw,*keys):
        return dict(raw=raw,keys=keys,joined=True,group=1,complete=bool(keys),word=bool(keys))
    def fut(*tail,root="oku",end="ADJ",prefix=()):
        return key(root,"VERB",*prefix,"PART_FUT",*tail,end=end)
    def tam(person="3_SING",root="oku",prefix=()):
        return key(root,"VERB",*prefix,"TAM_FUT","AGR_"+person)
    p=fut()
    t=tam()
    p3=fut("POSS_3_SING")
    n3=fut("POSS_3_SING",end="NOUN")
    p2=fut("POSS_2_PLUR")
    n2=fut("POSS_2_PLUR",end="NOUN")
    npl=fut("NUMBER_PL","CASE_ACC",end="NOUN")
    lex=key("okuyacak","NOUN")
    def try_path(a,*keys,left=(),right=(),allow=()):
        seq=[*left,u("örnek",a,*keys),*right]
        return inspect_future(seq,len(left),[a],allow)
    def trace(r,m=BASE):
        return r["rule40"][m]
    def stays(r,a):
        return all(r[m]==[a] for m in MODES[1:])
    def ctx(*words):
        return context([u("söz",p),*words],0)
    q=u("mı",key("mı","PART"))
    q2=u("misiniz",key("mi","PART","COP_PRESENT","AGR_2_PLUR",end="VERB"))
    det=u("bir",key("bir","DET"))
    adj=u("yeni",key("yeni","ADJ"))
    noun=u("kitap",key("kitap","NOUN"))
    obj=u("kitabı",key("kitap","NOUN","CASE_ACC"))
    plural=u("kitaplar",key("kitap","NOUN","NUMBER_PL"))
    prep=u("için",key("için","ADP"))
    said=u("dedi",key("de","VERB","TAM_PAST","AGR_3_SING"))
    cap=u("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    imp=u("gel",key("gel","VERB","TAM_IMP","AGR_2_SING"))
    conj=u("ve",key("ve","CONJ"))
    gen=u("Ece'nin",key("ece","PROPN","CASE_GEN"))
    yours=u("sizin",key("siz","PRON","CASE_GEN"))
    report=u("haberi",key("haber","NOUN","POSS_3_SING"))
    manner=u("şekilde",key("şekil","NOUN","CASE_LOC"))
    temp=u("zaman",key("zaman","NOUN"))
    limit=u("kadar",key("kadar","ADP"))
    check("Dal",applicable40("K16.2",[p]))
    check("Diğer dal",not applicable40("K02.2",[p]))
    check("Çoklu",not applicable40("K16.2",[p,t]))
    check("Çelişki",not applicable40("K16.2",["!"]))
    check("Sessiz",not applicable40("K16.2",[]))
    check("Niteleme",role(v(p))==ADJ)
    check("Adlaşma",role(v(n3))==NOM)
    check("Çekim",role(v(t))==VERB)
    check("Sözlük",role(v(lex))==LEX)
    check("Uyumlu çekim",related(v(p),v(t)))
    check("İyelik ve eksiz çekim",not related(v(p3),v(t)))
    check("Adlaşma çifti",related(v(p2),v(n2)))
    check("Üçüncü tekil çifti",related(v(p3),v(n3)))
    check("Çoğul belirtme",stem(v(npl)) is None)
    check("Farklı kişi",not related(v(p2),v(n3)))
    check("Farklı kök",not related(v(p),v(tam(root="yaz"))))
    check("Farklı çatı",not related(v(p),v(tam(prefix=("VOICE_PASS",)))))
    check("Yeterlik",related(v(fut(prefix=("ABILITY",))),v(tam(prefix=("ABILITY",)))))
    check("Olumsuz",not related(v(fut(prefix=("NEG",))),v(t)))
    check("Çekim kişisi",related(v(fut("POSS_1_SING")),v(tam("1_SING"))))
    check("Sözlük gövdesi",stem(v(lex)) is None)
    check("Tamlayan kişi",genitive(v(yours["keys"][0]))=="2_PLUR")
    check("Özel ad",genitive(v(gen["keys"][0]))=="3_SING")
    check("Nesne tamlayan olmaz",not genitive(v(obj["keys"][0])))
    check("Baş uzaklığı",ctx(adj,det,noun)["head"]["distance"]==3)
    check("Bağlaç",not ctx(conj,noun)["heads"])
    check("İlgeç",ctx(prep,noun)["link"] and not ctx(prep,noun)["head"])
    check("Kesik grup",not ctx(dict(noun,group=2))["heads"])
    check("Kopuk birim",not ctx(dict(noun,joined=False))["head"])
    check("Noktalama",not ctx(u(","),noun)["head"])
    check("Sonraki yüklem",ctx(noun,cap)["later"])
    check("Emri sayma",not ctx(noun,imp)["later"])
    check("Çoğul",ctx(plural)["head"]["plural"])
    check("Hâl",ctx(obj)["head"]["case"])
    check("Bağlı çoğul",ctx(plural,conj,noun)["coordinated"])
    check("Soru eki",bool(ctx(q2)["question"]))
    check("Soru adaşı",not ctx(u("mi",key("mi","NOUN")))["question"])
    check("Sınır ötesi",not ctx(conj,q)["question"])
    check("Soru yolu",try_path(p,t,right=[q])["dar40"]==[t])
    check("Aktarım",try_path(p,t,right=[said])["ek40"]==[t])
    check("İzinli küme",stays(try_path(p,t,right=[q],allow=[p]),p))
    check("Tek aday",stays(try_path(p,right=[q]),p))
    check("Kök rakibi",stays(try_path(p,tam(root="al"),right=[q]),p))
    check("Çift anahtar",stays(try_path(p,t,t.replace('"-"','"VERB"'),right=[q]),p))
    check("İlgeç bağı",try_path(p3,n3,right=[prep])["dar40"]==[n3])
    check("İçerik ve kişi",try_path(p2,n2,left=[yours],right=[report])["dar40"]==[n2])
    check("Kişi engeli",stays(try_path(p2,n2,left=[gen],right=[report,cap]),p2))
    check("Genişleyen öbek",try_path(t,p,right=[adj,det,noun])["dar40"]==[p])
    check("Çoğul nesne bağı",try_path(t,p,left=[obj],right=[plural,conj,noun])["dar40"]==[p])
    medium=try_path(t,p,right=[plural,cap])
    check("Orta kanıt",medium["dar40"]==[t] and medium["ek40"]==[p])
    check("Basit baş",try_path(t,p,right=[noun])["ek40"]==[t])
    check("Geniş baş",try_path(t,p,right=[noun])["genis40"]==[p])
    check("Derece rakibi",try_path(p,t,right=[limit])["genis40"]==[t])
    check("Tarz ana karar",try_path(p,t,right=[manner])["ek40"]==[p])
    check("Zaman rakibi",try_path(p3,n3,right=[temp])["genis40"]==[n3])
    check("Sözlük yolunu değiştirme",stays(try_path(lex,p,t,right=[q]),lex))
    check("Sözlük riski",trace(try_path(lex,p))["tier"]==1)
    check("Karşı kanıt",trace(medium)["tier"]==3)
    check("Karar sonrası risk",trace(medium,"ek40")["tier"]==0)
    check("Zayıf bağ",trace(try_path(p,t,right=[limit]))["tier"]==1)
    check("Çatışma",trace(try_path(p2,n2,left=[gen],right=[report,cap]))["tier"]==2)
    check("Baş ve niteleme",trace(try_path(p,t,right=[det,noun,cap]))["tier"]==0)
    check("Birden çok sahip",try_path(p2,n2,left=[u("onun",*gen["keys"],*yours["keys"])],
                                  right=[report])["dar40"]==[p2])
    check("Adres bağımsızlığı",try_path(t,p,right=[dict(plural,address="x"),cap])==medium)
    check("Aday sırası",try_path(p,t,lex,right=[q])==try_path(p,lex,t,right=[q]))
    check("Boş payda",pct(1,0) is None)
    check("Sabit payda",pct(1,4)==25)
    check("Erteleme yok",not held(3,POLICIES[0]))
    check("Dar erteleme",[held(k,POLICIES[1]) for k in range(4)]==[False,False,False,True])
    check("Çatışma sınırı",[held(k,POLICIES[2]) for k in range(4)]==[False,False,True,True])
    check("Geniş erteleme",[held(k,POLICIES[3]) for k in range(4)]==[False,True,True,True])
    ref=dict(status="multiple",gold_key=p,selector="match")
    check("Doğru",state([p],ref)=="doğru")
    check("Yanlış",state([t],ref)=="yanlış")
    check("Puan dışı",state([p],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Kayıp",transition([p],[t],ref)["lost"]==1)
    check("Farklı yanlış",transition([n3],[t],ref)["wrong_again"]==1)
    check("Tablo güvenliği",cell("=1")=="'=1")
    # Aynı risk, üç farklı kaynak durumu. Kaynaklar yalnız ölçüme verilir.
    def sample(idx,state_name):
        rules={k:dict(tier=3,signal="karşı",role=ADJ) for k in MODES}
        return dict(address=str(idx),raw="x",context="x",branch="K16.2",comparison="",gold=p,
            status="root_gap" if state_name=="ölçülemedi" else "multiple",rule40=pack(rules),
            **{k:pack([p]) for k in MODES},**{k+"_state":state_name for k in MODES})
    rows=[sample(i,x) for i,x in enumerate(("doğru","yanlış","ölçülemedi"))]
    scenarios,tickets,bins=evaluate(rows)
    a,b=scenarios[:2]
    check("Erteleme öncesi",a["scored"]==2 and a["correct"]==a["wrong"]==a["gap"]==1)
    check("Erteleme maliyeti",b["held"]==3 and b["held_correct"]==b["held_wrong"]==b["held_gap"]==1)
    check("Tümünü erteleme",b["agreement_pct"] is None and b["coverage_pct"]==b["raw_correct_pct"]==0)
    check("Ertelenen koruma",b["protected_held"]==1 and b["protected_kept"]==0)
    check("Risk adresleri",len(tickets)==12 and len(bins)==4)
    return passed
