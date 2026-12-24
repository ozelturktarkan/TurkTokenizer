"""Kullanıcı koşusunun başında çalışan yapay denetimler."""
import json
from experiments.p521_dort_dal_uyumu.bag import parse
from .hazirla import require
from .bag import (BASE, MODES, REFERENCES, NEW, AXES, PARTS, PART_BY_AXIS, P3, ACC, DAT,
                  evidence, select, decide, neighborhood, pools, axis)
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
                base_forms=0,degree=False,left_object=False,linker=False,through=False,modifier=False,
                becoming=False,predicate=False,existential=False,compound=False,full_forms=0,
                postpositional=False,left_linker=False,apostrophe=False,next_pronoun=False),**kw)
    def ctx(**kw):
        return dict(dict(verb=False,clause=False,caused=False,part=False,distance=0,simple=False,
                         possessed=False,adj=False,farther=False,right=""),**kw)
    def ev(kind,base,current,rival,raw="örnek",c=None,root=None,**kw):
        v=evidence(kind,raw,*parse([base,current,rival]),flags(**kw),c or ctx(),root or {})
        return v[0] if v else None
    def sample(before,choices,branch="K02.2",allowed=(),previous=(),weak=(),level=0,**kw):
        return dict(i=0,branch=branch,ek32=[before],ek35=[before],candidates=[before,*choices],
                    allowed=list(allowed),facts33=dict(votes=[dict(key=k) for k in previous],signals=flags(**kw)),
                    facts35=dict(options=[dict(key=k,level=0,source="yol") for k in weak]),
                    rule35={BASE:dict(level=level)})
    def option(k,kind,level):
        return dict(key=k,axis=kind,level=level,reason="yapay")
    old,review,ad,poss=AXES
    check("Koşul kümesi",BASE=="ek35" and len(set(MODES))==8 and len(NEW)==6)
    check("Grup adları",list(PART_BY_AXIS.values())==list(PARTS))
    check("Eski öneri",axis("k","K02.2",{"k"},set())==old)
    check("İnceleme önerisi",axis("k","K04.2",set(),{"k"})==review)
    check("Ad önerisi",axis("k","K02.2",set(),set())==ad)
    check("İyelik önerisi",axis("k","K04.2",set(),set())==poss)
    rejects("Tanımsız koşul",lambda:select(["k"],[],"ek32"))
    cl={k:"çelişki" for k in MODES}
    obj=dict(raw="söz",**{k:["!"] for k in REFERENCES})
    entry=dict(raw="söz",**{k:json.dumps(["!"]) for k in REFERENCES})
    def clash(prev,values):
        return conflict_record("a",prev,obj,values)
    check("Eski sütun gerekmiyor",clash({"a":entry},cl)==entry and "ek32" not in cl)
    check("Çelişkisiz satır",clash({},{k:"doğru" for k in MODES}) is None)
    rejects("Eksik koşul",lambda:clash({"a":entry},{k:v for k,v in cl.items() if k!=BASE}))
    rejects("Değişen çelişki adresi",lambda:clash({},cl))
    rejects("Koşullarda farklı çelişki",lambda:clash({"a":entry},dict(cl,ek36="yanlış")))
    rejects("Değişen temel yol",lambda:clash({"a":dict(entry,ek35="[]")},cl))
    rejects("Eksik ortak sütun",lambda:clash({"a":dict(raw="söz")},cl))
    noun=key("incelik","NOUN","CASE_INS")
    derived=key("ince","ADJ","A_NESS","CASE_INS",end="NOUN")
    check("Adın bağımsız çekimi",ev(old,noun,derived,noun,det=True,base_forms=4)==2)
    check("Yetersiz ad çekimi",ev(old,noun,derived,noun,det=True,base_forms=2)==0)
    check("Zayıf ad desteği",ev(old,noun,derived,noun,det=True,base_forms=3)==1)
    check("Sıfatın ad çekimi",ev(old,noun,derived,noun,det=True,base_forms=5,root=dict(stem_forms=2))==0)
    check("Derece engeli",ev(old,noun,derived,noun,det=True,degree=True,base_forms=4)==0)
    check("Belirleyici yok",ev(old,noun,derived,noun,base_forms=6)==0)
    meeting=key("görüşme","NOUN","CASE_LOC")
    action=key("görüş","VERB","VN_MA","CASE_LOC",end="NOUN")
    check("Çift kök desteği",ev(old,meeting,action,meeting,det=True,base_forms=6,root=dict(stem_forms=4))==2)
    check("Solda nesne",ev(old,meeting,action,meeting,det=True,base_forms=6,left_object=True,root=dict(stem_forms=4))==0)
    p=key("görev","NOUN",P3)
    acc=key("görev","NOUN",ACC)
    caus=key("çalış","VERB","VOICE_CAUS","VN_MA",P3,end="NOUN")
    passive=key("yap","VERB","VOICE_PASS","VN_MA",P3,end="NOUN")
    finite=key("gör","VERB","TAM_PAST","AGR_3_SING")
    ol=key("ol","VERB","VN_MA",P3,end="NOUN")
    adv=key("iyi","ADV")
    wrong=key("yap","VERB","VN_MA","POSS_2_SING",end="NOUN")
    def right(*units):
        return neighborhood([u("görevi",p,acc),*units],0)
    direct=right(u("çalıştırması",caus))
    check("İyelikli ettirgen",direct["clause"] and direct["caused"])
    check("Edilgen dışarıda",not right(u("yapılması",passive))["clause"])
    check("Kişi uyumsuz",not right(u("yapman",wrong))["clause"])
    check("Ol- bağı",not right(u("olması",ol))["clause"])
    check("Etkin yüklem",right(u("gördü",finite))["verb"])
    check("Öbek sınırı",not right(dict(u("gördü",finite),group=2))["verb"])
    check("Ayrı sözcük aralığı",not right(dict(u("gördü",finite),joined=False))["verb"])
    check("Noktalama sınırı",not right(u(","),u("gördü",finite))["verb"])
    check("İki sözcük",right(u("iyi",adv),u("gördü",finite))["distance"]==2)
    check("Başka nesne",not right(u("görevi",acc),u("gördü",finite))["verb"])
    check("Uzak yüklem",not right(*([u("iyi",adv)]*3),u("gördü",finite))["verb"])
    check("Güçlü nesne kanıtı",ev(review,p,p,acc,c=direct,owner=True)==2)
    check("Tamlayan yok",ev(review,p,p,acc,c=direct)==0)
    check("İyelik önde",ev(review,p,p,acc,owner=True,clear_owner=True)==0)
    check("Ol- engeli",ev(review,p,p,acc,c=direct,owner=True,becoming=True)==0)
    check("Niteleyen fiilimsi",ev(review,p,p,acc,c=ctx(verb=True,distance=1),owner=True,modifier=True)==1)
    check("Dolaylı eylem adı",ev(review,p,p,acc,c=ctx(clause=True,distance=2),owner=True)==1)
    check("Sıfat-fiil olmayan yol",ev(review,p,p,acc,c=ctx(clause=True,distance=2,part=True),owner=True)==0)
    check("İnceleme sıfatı",ev(review,p,p,key("as","NOUN","WITH",end="ADJ"),owner=True)==0)
    dat=key("kap","NOUN",DAT)
    adj=key("kaba","ADJ")
    head=key("insan","NOUN","NUMBER_PL")
    check("Yalın baş",ev(ad,dat,dat,adj,"kaba",det=True,head=True,c=ctx(simple=True))==2)
    check("İyelikli baş",ev(ad,dat,dat,adj,"kaba",det=True,head=True,c=ctx(simple=True,possessed=True))==1)
    check("Sağ baş yok",ev(ad,dat,dat,adj,"kaba",det=True)==0)
    check("Yazım uymaz",ev(ad,dat,dat,adj,"kap",det=True,head=True) is None)
    check("Tamlayanla ertele",ev(ad,dat,dat,adj,"kaba",det=True,head=True,owner=True)==0)
    reason=key("neden","NOUN")
    abl=key("ne","NOUN","CASE_ABL")
    check("Yalın ad",ev(ad,abl,abl,reason,"neden",det=True,full_forms=2)==2)
    check("Edat engeli",ev(ad,abl,abl,reason,"neden",det=True,full_forms=2,linker=True)==0)
    pron=key("ben","PRON",ACC)
    check("Kişi zamiri",ev(poss,p,p,pron,c=ctx(verb=True))==2)
    check("Zamir ve tamlayan",ev(poss,p,p,pron,c=ctx(verb=True),clear_owner=True)==0)
    proper=key("ayşe","PROPN",ACC)
    check("Kesmeli ad",ev(poss,p,p,proper,owner=True,apostrophe=True,c=direct)==2)
    check("Kesmeli ad ve varlık",ev(poss,p,p,proper,owner=True,apostrophe=True,existential=True)==0)
    written=key("yazı","NOUN")
    check("İyelikli baş ve edat",ev(poss,p,p,written,"yazı",left_linker=True,compound=True)==2)
    check("Yalın baş yetmez",ev(poss,p,p,written,"yazı",left_linker=True)==0)
    check("İkinci baş",ev(poss,p,p,adj,"kaba",owner=True,c=ctx(adj=True,farther=True))==2)
    check("Var ve ilgi",ev(poss,acc,acc,p,owner=True,clear_owner=True,existential=True)==2)
    check("Yalnız inceleme",select([p],[option(acc,review,0)],"ek36")[0]==[p])
    one=option(adj,ad,1)
    two=option(noun,old,2)
    check("Güçlü kanıt",select([p],[one,two],"ek36")[0]==[noun])
    check("Sıra bağımsızlığı",select([p],[one,two],"ek36")==select([p],[two,one],"ek36"))
    check("Tek koşul",select([p],[one,two],ad)[0]==[adj])
    check("Dar eşik",select([p],[one],"dar36")[0]==[p])
    check("Eşitlik",select([p],[one,dict(two,level=1)],"ek36")[1]["tied"])
    check("Seçenek yok",select([p],[],"ek36")[0]==[p])
    seq=[u("kaba",dat,adj),u("insanlar",head)]
    b=sample(dat,[adj,adj],det=True,head=True)
    result=decide(seq,b)
    check("Tekil özgün aday",result["ek36"]==[adj] and len(result["facts36"]["options"])==1)
    check("Tek dal karşılaştırması",result[ad]==result["dar36"]==[adj] and result[poss]==[dat])
    check("İzin dışı aday",decide(seq,dict(b,allowed=[dat]))["ek36"]==[dat])
    check("Eksik yol üretilmez",decide(seq,dict(b,candidates=[dat]))["ek36"]==[dat])
    check("Önceki güçlü bağ",decide(seq,dict(b,rule35={BASE:dict(level=2)}))["ek36"]==[dat])
    check("Önceki havuz",pools(sample(dat,[adj],previous=[adj]))[0]=={dat,adj})
    check("İnceleme havuzu",pools(sample(p,[acc],weak=[acc]))[1]=={acc})
    check("Ölçüm sırası",diagnose("x",dict(b,raw="kaba",context="bu kaba insanlar",**result),adj,PARTS[2])["selected"]==1)
    ref=dict(status="multiple",gold_key=adj,selector="match")
    check("Kazanım",transition([dat],[adj],ref)["fixed"]==1)
    check("Kayıp",transition([adj],[dat],ref)["lost"]==1)
    check("Koruma",transition([adj],[adj],ref)["retained"]==1)
    check("Farklı yanlış",transition([dat],[noun],ref)["wrong_again"]==1)
    check("Puan dışı",state([dat],dict(ref,status="pos_gap"))=="ölçülemedi")
    return passed
