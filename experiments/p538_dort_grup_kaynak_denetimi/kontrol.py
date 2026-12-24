"""Kullanıcı koşusunun başında çalışan yapay denetimler."""
import json
from experiments.p521_dort_dal_uyumu.bag import parse
from .hazirla import require
from .bag import (BASE, MODES, REFERENCES, NEW, AXES, PARTS, P3, P2, ACC, DAT, INS, LOC, PL,
                  select, decide, back, modifier, owned, object_link, environment, related, same_case)
from .olcum import conflict_record, state, transition
from .kaynak import diagnose


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def rejects(name,fn):
        try:
            fn()
        except ValueError:
            require(name not in passed,name)
            passed.append(name)
        else:
            raise ValueError(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def u(raw,*keys):
        return dict(raw=raw,keys=list(keys),joined=True,group=1,word=bool(keys),complete=bool(keys))
    def flags(**kw):
        return dict(dict(det=False,owner=False,clear_owner=False,head=False,attr_head=False,
                base_forms=0,finite=False,degree=False,left_object=False,linker=False,clause=False,through=False,modifier=False,
                becoming=False,predicate=False,existential=False,compound=False,full_forms=0,
                postpositional=False,left_linker=False,apostrophe=False,next_pronoun=False,end_of_sentence=False,
                left_gen=False,adjective=False,first=False,pronoun=False,adv_verb=False),**kw)
    def path(k):
        return parse([k])[0]
    def sample(prior,*extra,branch="K02.2",style="",allowed=(),strength=0,**kw):
        return dict(i=0,raw="örnek",context="örnek",branch=branch,ek32=[prior],ek37=[prior],
            candidates=[prior,*extra],allowed=list(allowed),
            facts33=dict(signals=flags(**kw),votes=[dict(key=z) for z in extra] if style=="old" else []),
            facts35=dict(options=[dict(key=z,source="yol",level=0) for z in extra] if style=="review" else []),
            rule35=dict(ek35=dict(level=strength)),rule36=dict(dar36=dict(level=0)),rule37=dict(ek37=dict(level=0)))
    def evaluate(b,*rest):
        return decide([u(b["raw"],*b["candidates"]),*rest],b)
    def ctx(**kw):
        return dict(environment([u("deneme")],0),**kw)
    check("Koşul kümesi",BASE=="ek37" and REFERENCES==("ek37","dar37") and len(set(MODES))==9 and len(NEW)==7)
    check("Dört grup",len(PARTS)==len(AXES)==4)
    rejects("Bilinmeyen koşul",lambda:select(["k"],[],"ek32"))
    cl={k:"çelişki" for k in MODES}
    obj=dict(raw="söz",**{k:["!"] for k in REFERENCES})
    entry=dict(raw="söz",**{k:json.dumps(["!"]) for k in REFERENCES})
    def clash(prev,values):
        return conflict_record("a",prev,obj,values)
    check("Eski sütun gerekmiyor",clash({"a":entry},cl)==entry and "ek32" not in cl)
    check("Çelişkisiz satır",clash({},{k:"doğru" for k in MODES}) is None)
    rejects("Eksik koşul",lambda:clash({"a":entry},{k:v for k,v in cl.items() if k!=BASE}))
    rejects("Değişen çelişki adresi",lambda:clash({},cl))
    rejects("Koşullarda farklı çelişki",lambda:clash({"a":entry},dict(cl,ek38="yanlış")))
    rejects("Değişen temel yol",lambda:clash({"a":dict(entry,dar37="[]")},cl))
    rejects("Eksik ortak sütun",lambda:clash({"a":dict(raw="söz")},cl))
    p=key("kitap","NOUN",P3)
    acc=key("kitap","NOUN",ACC)
    noun=key("kitap","NOUN")
    plural=key("kitap","NOUN",PL)
    dat=key("uzaklık","NOUN",DAT)
    der=key("uzak","ADJ","A_NESS",DAT,end="NOUN")
    move=key("taşı","VERB","TAM_PAST","AGR_3_SING")
    clause=key("taşı","VERB","VN_MA",P3,end="NOUN")
    passive=key("taşı","VERB","VOICE_PASS","VN_MA",P3,end="NOUN")
    cause=key("taşı","VERB","VOICE_CAUS","VN_MA",P3,end="NOUN")
    go=u("taşıdı",move)
    gov=u("taşıması",clause)
    adv=u("hızla",key("hızla","ADV"))
    adj=key("yaygın","ADJ")
    rival=key("yaygı","NOUN",P2)
    art=key("öğrenci","NOUN",P3)
    inf=key("taşı","VERB","INF_MAK",end="NOUN")
    check("İyelik ile belirtme",same_case(path(p),path(acc)))
    check("Kök farkı",not same_case(path(art),path(acc)))
    check("Kök türü farkı",not same_case(path(p),path(key("kitap","PROPN",ACC))))
    check("Sayı farkı",not same_case(path(p),path(key("kitap","NOUN",PL,ACC))))
    check("Etken fiilimsi",related(path(clause)))
    check("Edilgen fiilimsi",not related(path(passive)))
    check("Ayrı kişi",not related(path(key("taşı","VERB","VN_MA",P2,end="NOUN"))))
    check("Ek fiil",related(path(key("taşı","VERB","VOICE_CAUS","VN_MA",P3,"COP_GENERAL","AGR_3_SING"))))
    check("Eksik kişi birleştirilmez",not related(path(inf)) and not related(path(p)))
    def around(*rest):
        return environment([u("kitabı",p,acc),*rest],0)
    check("İlk yüklem",around(go,gov)["distance"]==0)
    check("İlk fiilimsi",around(gov)["distance"]==1)
    check("Zarf geçişi",around(adv,gov)["distance"]==2)
    check("Bağlaç sınırı",not around(u("ve",noun),gov)["governs"])
    check("Bitişiklik",not around(dict(gov,joined=False))["governs"])
    check("Başka öbek",not around(dict(gov,group=2))["governs"])
    check("Yalnız dört sözcük",not around(adv,adv,adv,adv,gov)["governs"])
    check("Edilgen aralık",around(u("taşınması",passive),gov)["blockers"]==[passive])
    check("Aynı konumda edilgen rakip",not around(u("x",passive,clause))["governs"])
    check("Edat aralığı",not around(u("üzere",noun),gov)["governs"])
    check("Tamlayan sınırı",not around(u("evin",key("ev","NOUN","CASE_GEN")),gov)["governs"])
    check("İyelikli ikinci baş",around(u("yaygın",adj),u("kitabı",p))["linked_head"]==[p])
    check("Başın eksiz alternatifi",not around(u("yaygın",adj),u("kitap",noun))["linked_head"])
    check("Birinci baş çekimi",around(u("kitaplar",plural))["plural"])
    def root(first,second,where=None,**kw):
        return back(path(first),path(second),flags(**kw),where or ctx(),path(second))[0]
    check("Kök ve mastar",root(der,dat,ctx(infinitive=True),det=True,base_forms=4)==3)
    check("Mastar eksik",root(der,dat,det=True,base_forms=4)==0)
    check("Çekim desteği",root(der,dat,ctx(infinitive=True),det=True,base_forms=1)==0)
    check("Derece engeli",root(der,dat,ctx(infinitive=True),det=True,degree=True,base_forms=5)==0)
    check("Zincir eşit değil",root(der,acc,ctx(infinitive=True),det=True,base_forms=6)==0)
    stem=key("uzak","ADJ","A_NESS",P3,end="NOUN")
    direct=key("uzaklık","NOUN",P3)
    check("Açık tamlayan",root(stem,direct,clear_owner=True,base_forms=2)==2)
    check("Fiilimsi engeli",root(stem,direct,clear_owner=True,clause=True,base_forms=2)==0)
    check("Zarf aralığı",root(stem,direct,clear_owner=True,through=True,base_forms=2)==0)
    check("Sağda baş",root(stem,direct,clear_owner=True,attr_head=True,base_forms=2)==0)
    check("Araç hâli",root(key("uzak","ADJ","A_NESS",INS,end="NOUN"),
          key("uzaklık","NOUN",INS),det=True,base_forms=3)==1)
    check("Çoğul ve ikinci yüklem",root(move,plural,ctx(earlier=True),det=True,end_of_sentence=True,base_forms=4)==3)
    def objlevel(where,**kw):
        return object_link(path(p),path(acc),flags(owner=True,**kw),where)[0]
    check("Tamlayan tek başına",objlevel(ctx(),clear_owner=True)==0)
    check("Sıfat-fiil ve eylem",objlevel(around(go),modifier=True)==3)
    check("Sağda ol-",objlevel(around(go),modifier=True,becoming=True)==0)
    check("Sağda var",objlevel(around(go),modifier=True,existential=True)==0)
    check("Edat engeli",objlevel(around(go),modifier=True,postpositional=True)==0)
    check("Kesmeli ayrı",objlevel(around(go),modifier=True,apostrophe=True)==0)
    check("Ettirgen aralığı",objlevel(around(adv,u("taşıtması",cause)))==2)
    check("Uzun bağ karşılaştırması",objlevel(around(adv,adv,gov),clear_owner=True)==1)
    def mod(where,**kw):
        return modifier(path(rival),path(adj),flags(**kw),where,"yaygın")[0]
    check("Derece ve sıfat",mod(ctx(),det=True,degree=True)==3)
    check("Kişi kökü güçlü",mod(ctx(),det=True,degree=True,base_forms=4)==0)
    check("Tek çekim tanığı ve derece",mod(ctx(),det=True,degree=True,base_forms=1)==0)
    check("Çekim desteği ve sağ baş",mod(ctx(linked_head=[p]),det=True,base_forms=1)==0)
    check("Eşitlik hâlinde derece",modifier(path(key("in","NOUN","CASE_EQU")),path(key("ince","ADJ")),
          flags(det=True,degree=True,base_forms=4),ctx(),"ince")[0]==2)
    check("Sağdaki tamlama",mod(ctx(linked_head=[p]),det=True)==2)
    check("Sol tamlayan",mod(ctx(),det=True,owner=True,degree=True)==0)
    check("Sağdaki edat",mod(ctx(right="kadar"),det=True,linker=True,degree=True)==0)
    check("Eksiz tür ve sağ baş",modifier(path(dat),path(adj),flags(det=True),ctx(plural=True),"yaygın")[0]==2)
    check("Edat ve ad",modifier(path(dat),path(noun),flags(det=True,linker=True),ctx(right="gibi"),"kitap")[0]==2)
    check("Önceki tamlayan",modifier(path(dat),path(noun),flags(det=True,linker=True,left_gen=True),
          ctx(right="gibi",boundary=False),"kitap")[0]==0)
    check("Emir",modifier(path(rival),path(key("oku","VERB","TAM_IMP","AGR_2_PLUR")),
          flags(det=True),ctx(left="bir"),"okuyun")[0]==3)
    proper=key("deniz","PROPN",P3)
    proper_acc=key("deniz","PROPN",ACC)
    def prop(raw,where,**kw):
        return owned(path(proper),path(proper_acc),flags(owner=True,apostrophe=True,**kw),where,raw)[0]
    check("Kesmeli yöneten",prop("Deniz’i",around(adv,gov))==3)
    check("Kesmeli yakın fiilimsi",prop("Deniz’i",around(gov))==0)
    check("Kesme kök içinde",prop("Den’i",around(adv,gov))==0)
    check("Özel adda varlık",prop("Deniz’i",around(adv,gov),existential=True)==0)
    check("Edat tamlayan olamaz",owned(path(acc),path(p),flags(left_linker=True),around(go),"kitabı")[0]==0)
    check("Niteleyici ve ileride baş",owned(path(p),path(adj),flags(owner=True,clear_owner=True),
          ctx(linked_head=[art]),"yaygın")[0]==2)
    w=dict(axis=AXES[0],key=dat,level=2,reason="örnek")
    check("Dar eşik",select([der],[w],"dar38")[0]==[der])
    check("Ortak eşik",select([der],[w],"ek38")[0]==[dat])
    check("Geniş eşik",select([der],[dict(w,level=1)],"genis38")[0]==[dat])
    check("İnceleme düzeyi",select([der],[dict(w,level=0)],"genis38")[0]==[der])
    check("Eşit kanıt",select([der],[w,dict(w,key=p)],"ek38")[1]["tied"])
    check("Tek dal yalıtımı",select([der],[w],AXES[1])[0]==[der])
    b=sample(p,acc,branch="K04.2",style="review",owner=True,modifier=True)
    outcome=evaluate(b,go)
    check("İnceleme seçimi",outcome["ek38"]==[acc] and outcome[AXES[1]]==[acc])
    check("Aday izni",evaluate(dict(b,allowed=[p]),go)["facts38"]["options"]==[])
    check("Önceki kanıtı koru",evaluate(dict(b,rule37=dict(ek37=dict(level=1))),go)["ek38"]==[p])
    check("Önceki aday",evaluate(sample(p,acc,style="old"))["facts38"]["options"][0]["axis"]==AXES[0])
    check("Ad grubu",evaluate(sample(p,acc))["facts38"]["options"][0]["axis"]==AXES[2])
    check("İyelik grubu",evaluate(sample(p,acc,branch="K04.2"))["facts38"]["options"][0]["axis"]==AXES[3])
    q=diagnose("x",dict(b,**outcome),acc,PARTS[1],{"x":("örnek","not","kontrol")})
    check("İnceleme etiketi ve kazanım",q["fixed"]==q["question"]==1 and q["stage"]=="eşleşti")
    rejects("Grup kayması",lambda:diagnose("x",dict(b,**outcome),acc,PARTS[0],{}))
    ref=dict(status="multiple",gold_key=acc,selector="match")
    check("Kazanım sayımı",transition([p],[acc],ref)["fixed"]==1)
    check("Kayıp sayımı",transition([acc],[p],ref)["lost"]==1)
    check("Koruma sayımı",transition([acc],[acc],ref)["retained"]==1)
    check("Farklı yanlış",transition([p],[noun],ref)["wrong_again"]==1)
    check("Puan dışı",state([acc],dict(ref,status="pos_gap"))=="ölçülemedi")
    return passed
