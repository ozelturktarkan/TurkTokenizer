"""Kullanıcı koşusunun başında çalışan yapay denetimler."""
import json
from experiments.p521_dort_dal_uyumu.bag import parse
from .hazirla import require
from .bag import (BASE, MODES, REFERENCES, NEW, AXES, PARTS, BROAD, P3, ACC, DAT, ABL,
                  select, decide, stem_matches, derive, proper, copula, surroundings, contextual, other)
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
                postpositional=False,left_linker=False,apostrophe=False,next_pronoun=False),**kw)
    def path(k):
        return parse([k])[0]
    def sample(raw,prior,wide=None,*,options=None,tied=False,allowed=(),extra=(),**kw):
        wide=wide or prior
        if options is None:
            options=[wide] if prior!=wide else []
        return dict(i=0,raw=raw,context=raw,dar36=[prior],ek36=[wide],branch="K04.2",
                    candidates=list(dict.fromkeys([prior,wide,*options,*extra])),allowed=list(allowed),
                    facts33=dict(signals=flags(**kw)),facts36=dict(context=dict(clause=tied,verb=True,right=""),
                    options=[dict(key=k,level=2 if tied else 1) for k in options]),rule36={BROAD:dict(tied=tied)})
    def evaluate(row,*rest):
        return decide([u(row["raw"],*row["candidates"]),*rest],row)
    check("Koşul kümesi",BASE=="dar36" and BROAD=="ek36" and len(set(MODES))==9 and len(NEW)==7)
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
    rejects("Koşullarda farklı çelişki",lambda:clash({"a":entry},dict(cl,ek37="yanlış")))
    rejects("Değişen temel yol",lambda:clash({"a":dict(entry,dar36="[]")},cl))
    rejects("Eksik ortak sütun",lambda:clash({"a":dict(raw="söz")},cl))
    dat=key("hastalık","NOUN",DAT)
    der=key("hasta","ADJ","A_NESS",DAT,end="NOUN")
    def root(first,second,**kw):
        return derive(path(first),path(second),flags(**kw))[0]
    check("Aynı dış çekim",root(der,dat,det=True,finite=True,base_forms=4)==2)
    check("Yönelme ve yüklem",root(der,dat,det=True,base_forms=4)==0)
    check("Ad çekimi yetersiz",root(der,dat,det=True,finite=True,base_forms=2)==0)
    check("Sıfat derecesi",root(der,dat,det=True,degree=True,finite=True,base_forms=4)==0)
    check("Çekim farklı",root(der,key("hastalık","NOUN",ACC),det=True,finite=True,base_forms=4)==0)
    check("İkinci çoğul iyelik",root(key("hasta","ADJ","A_NESS","POSS_2_PLUR",end="NOUN"),
          key("hastalık","NOUN","POSS_2_PLUR"),base_forms=6,det=True)==0)
    check("Araç hâli",root(key("olası","ADJ","A_NESS","CASE_INS",end="NOUN"),
          key("olasılık","NOUN","CASE_INS"),det=True,base_forms=4)==0)
    gen=key("boş","ADJ","A_NESS",P3,end="NOUN")
    noun=key("boşluk","NOUN",P3)
    check("Açık tamlayan",root(gen,noun,clear_owner=True,base_forms=4)==1)
    check("Yüklem ile iyelik",root(gen,noun,clear_owner=True,finite=True,base_forms=4)==2)
    check("Sağ baş rakibi",root(gen,noun,clear_owner=True,attr_head=True,base_forms=4)==0)
    check("Yardımcı fiil",root(gen,noun,clear_owner=True,becoming=True,base_forms=4)==0)
    check("Fiilimsi kapsamı",root(gen,noun,clear_owner=True,clause=True,base_forms=4)==0)
    check("Arada zarf bulunan fiilimsi",root(gen,noun,clear_owner=True,through=True,base_forms=4)==0)
    yes=sample("hastalığa",der,dat,det=True,base_forms=4,finite=True)
    check("Kök koşulu",evaluate(yes)["kok37"]==[dat])
    check("Ayrı koşul",evaluate(yes)["kesme37"]==[der])
    check("İzin filtresi",evaluate(dict(yes,allowed=[der]))["ek37"]==[der])
    check("Aday üretme yok",evaluate(dict(yes,candidates=[der]))["ek37"]==[der])
    k=key("kuran","PROPN",ACC)
    short=key("kura","PROPN","POSS_2_SING",ACC)
    former=key("kuran","PROPN",P3)
    check("Düz kesme",stem_matches("Kuran'ı",path(k)))
    check("Eğri kesme",stem_matches("Kuran’ı",path(k)))
    check("Kısaltılmış kök",not stem_matches("Kuran'ı",path(short)))
    check("Kök sonu korunur",not stem_matches("Devam'ı",path(key("deva","PROPN",ACC))))
    check("Kök içi iyelik",not stem_matches("Son'u",path(key("so","PROPN","POSS_2_SING",ACC))))
    check("Kesmesiz yazım",not stem_matches("Kuranı",path(k)))
    check("İki kesme",not stem_matches("Ku'ran'ı",path(k)))
    check("Boş ek",not stem_matches("Kuran'",path(k)))
    check("Özel ad türü",not stem_matches("Kuran'ı",path(key("kuran","NOUN",ACC))))
    check("Belirtme şartı",not stem_matches("Kuran'ı",path(former)))
    tie=sample("Kuran'ı",former,options=[k,short],tied=True,owner=True,clear_owner=True,apostrophe=True)
    check("Eşitliği kökle çöz",evaluate(tie)["ek37"]==[k])
    check("Aday sırası",evaluate(tie)==evaluate(dict(tie,candidates=list(reversed(tie["candidates"])))))
    check("Tam kök yoksa koru",evaluate(dict(tie,allowed=[short,former]))["ek37"]==[former])
    stop=sample("Son'u",key("son","PROPN",ACC),key("so","PROPN","POSS_2_SING",ACC),apostrophe=True)
    check("Komut adı",evaluate(stop)["ek37"]==stop[BASE])
    pron=key("o","PRON","CASE_GEN")
    link=key("ile","ADP")
    gen2=key("siz","PRON","CASE_GEN")
    parallel=surroundings([u("Onun",pron),u("Venüs'ü",k),u("ile",link),u("sizin",gen2)],1)
    check("Paralel öbekler",parallel["parallel"])
    check("İyelik uyarısı",proper("Kuran'ı",path(k),flags(owner=True),dict(verb=True,clause=False,right="ile"),parallel)[0]==1)
    check("Yalnız tam kök yetmez",proper("Kuran'ı",path(k),flags(),dict(verb=False,clause=False,right=""),dict(parallel=False))[0]==0)
    p=key("görev","NOUN",P3)
    acc=key("görev","NOUN",ACC)
    tags=("VOICE_CAUS","VN_MA",P3,"COP_GENERAL","AGR_3_SING")
    def verb(*t):
        return key("çalış","VERB",*t)
    witness=verb(*tags)
    check("Ettirgen ve ek fiil",copula(path(witness)))
    check("Eylem adı türü",copula(path(verb("VOICE_CAUS","VN_IS",*tags[2:]))))
    check("Ettirgen eksik",not copula(path(verb(*tags[1:]))))
    check("Ek fiil eksik",not copula(path(verb(*tags[:-2]))))
    check("Edilgen ek",not copula(path(verb("VOICE_PASS",*tags))))
    check("İkinci tekil iyelik",not copula(path(verb(*tags[:2],"POSS_2_SING",*tags[3:]))))
    check("Kişi uyuşmazlığı",not copula(path(verb(*tags[:-1],"AGR_1_SING"))))
    check("Dış hâl ekine geçme",not copula(path(verb(*tags[:3],DAT,*tags[3:]))))
    check("Ayrı adaylardan ek alma",not surroundings([u("görevi",p),u("x",verb(*tags[:3]),verb(*tags[1:]))],0)["witnesses"])
    right=u("çalıştırmasıdır",witness)
    b=sample("görevi",p,extra=[acc],clear_owner=True,owner=True)
    check("Ek fiilli nesne",evaluate(b,right)["bag37"]==[acc])
    check("Başka grup değişmez",evaluate(b,right)["diger37"]==[p])
    check("Öbek sınırı",evaluate(b,dict(right,group=2))["ek37"]==[p])
    check("Ayrı aralık",evaluate(b,dict(right,joined=False))["ek37"]==[p])
    check("Nokta sınırı",evaluate(b,u("."),right)["ek37"]==[p])
    check("Belirsiz tamlayan",evaluate(sample("görevi",p,extra=[acc],owner=True),right)["ek37"]==[p])
    check("Yardımcı fiil engeli",evaluate(sample("görevi",p,extra=[acc],clear_owner=True,becoming=True),right)["ek37"]==[p])
    check("Kök değişmez",evaluate(sample("görevi",p,extra=[key("ad","NOUN",ACC)],clear_owner=True),right)["ek37"]==[p])
    check("İzin dışı nesne",evaluate(dict(b,allowed=[p]),right)["ek37"]==[p])
    captain=key("kaptan","NOUN")
    abl=key("kap","NOUN",ABL)
    eat=u("yiyor",key("ye","VERB","TAM_PROG","AGR_3_SING"))
    alt=sample("kaptan",captain,extra=[abl],det=True)
    check("Kaynak karşılaştırması",evaluate(alt,eat)["yorum37"]==[abl])
    check("Yorum ana seçime geçmez",evaluate(alt,eat)["ek37"]==[captain])
    check("Eylemsiz ayrılma",evaluate(alt)["yorum37"]==[captain])
    check("Zamir ve edat",other(path(p),path(key("ben","PRON",ACC)),flags(left_linker=True))[0]==2)
    check("Sağ baş ve sıfat",other(path(p),path(key("yeni","ADJ")),flags(left_linker=True,head=True))[0]==2)
    check("Sıfat ve yüklem",other(path(p),path(key("yeni","ADJ")),flags(left_linker=True,head=True,predicate=True))[0]==0)
    check("Ayrı ad çekimleri",other(path(key("yar","VERB","VN_IS",DAT,end="NOUN")),path(key("yarış","NOUN",DAT)),flags(det=True,base_forms=5))[0]==2)
    w=dict(axis="kok37",key=dat,level=1,shadow=False,reason="örnek")
    check("Dar eşik",select([der],[w],"dar37")[0]==[der])
    check("Geniş eşik",select([der],[w],"ek37")[0]==[dat])
    check("Eşitlikte önceki",select([der],[w,dict(w,key=p)],"ek37")[0]==[der])
    check("Puan dışı sayaç",diagnose("x",dict(b,**evaluate(b,right)),acc,PARTS[-1],False)["fixed"]==0)
    check("Yeni kazanım",diagnose("x",dict(b,**evaluate(b,right)),acc,PARTS[-1],True)["fixed"]==1)
    ref=dict(status="multiple",gold_key=acc,selector="match")
    check("Kazanım sayımı",transition([p],[acc],ref)["fixed"]==1)
    check("Kayıp sayımı",transition([acc],[p],ref)["lost"]==1)
    check("Koruma sayımı",transition([acc],[acc],ref)["retained"]==1)
    check("Farklı yanlış",transition([p],[noun],ref)["wrong_again"]==1)
    check("Puan dışı",state([acc],dict(ref,status="pos_gap"))=="ölçülemedi")
    return passed
