"""P539 paketinin kullanıcı koşusundaki yapay sınamaları."""
import json
from experiments.p521_dort_dal_uyumu.bag import parse
from .hazirla import require
from .bag import (BASE,WIDE,OLD,MODES,REFERENCES,NEW,PARTS,AXES,HISTORY,ACC,DAT,INS,P2,P3,PL,LOC,GEN,
                  environment,weak_change,strong_change,select,decide,signals)
from .olcum import conflict_record,state,transition
from .erteleme import ratio,category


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
    def context(**kw):
        return dict(environment([u("x")],0),**kw)
    def around(*rest):
        return environment([u("x"),*rest],0)
    check("Koşul adları",len(MODES)==len(set(MODES))==11 and len(NEW)==8)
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
    rejects("Koşullarda farklı çelişki",lambda:clash({"a":entry},dict(cl,ek39="yanlış")))
    rejects("Değişen temel yol",lambda:clash({"a":dict(entry,genis38="[]")},cl))
    rejects("Eksik ortak sütun",lambda:clash({"a":dict(raw="söz")},cl))
    def pathinfo(root,pos,*tags,end=None):
        return path(key(root,pos,*tags,end=end))
    p=key("karar","NOUN",P3)
    acc=key("karar","NOUN",ACC)
    noun=key("karar","NOUN")
    gen=key("ver","VERB","PART_FUT",GEN,end="NOUN")
    fut=key("ver","VERB","PART_FUT",P2,end="ADJ")
    pred=key("bekle","VERB","TAM_FUT","AGR_1_SING")
    part=key("bekle","VERB","PART_FUT","POSS_1_SING",end="ADJ")
    imp=key("de","VERB","TAM_IMP","AGR_2_SING")
    link=key("de","CONJ")
    de=u("de",link,imp)
    act=key("ört","VERB","PART_DIK","CASE_ABL",end="NOUN")
    cover=u("örttükten",act)
    head=key("tez","NOUN",P3,DAT)
    left=u("vereceğin",fut,gen)
    target=u("kararı",p,acc)
    right=u("bekleyeceğim",pred,part)
    seq=[left,target,right]
    c=environment(seq,1)
    check("İki yan",c["left_future"]==[fut] and c["left_gen"]==[gen] and c["predicate"]==[pred] and c["right_part"]==[part])
    check("Başka kök fiilimsi sayılmaz",not around(u("x",pred,fut))["right_part"])
    check("Emir tek başına",around(u("de",imp))["action"]==[imp])
    check("Bağlaç ile emir",not around(de)["action"] and around(de)["function"]==[link])
    check("Bağlaç sonrası",around(de,cover)["following"]==[2,[act]])
    check("Ara ad",around(de,u("karar",noun),cover)["following"]==[3,[act]])
    check("İlk fiilimsinin çatısı",not around(de,u("x",key("ört","VERB","VOICE_PASS","PART_DIK","CASE_ABL",end="NOUN")),cover)["following"])
    check("Kopuk bağ",not around(de,dict(cover,joined=False))["following"])
    check("Öbek değişimi",not around(de,dict(cover,group=2))["following"])
    check("Bağlaç sınırı",not around(de,u("ve",link),cover)["following"])
    check("Pencere",not around(de,*([u("karar",noun)]*4),cover)["following"])
    check("Başın yönelmesi",around(u("tezine",head))["head_dat"]==[head])
    check("Başta kişi eksik",not around(u("teze",key("tez","NOUN",DAT)))["head_dat"])
    check("Ayrı yollardan ek alınmaz",not around(u("x",p,key("karar","NOUN",DAT)))["head_dat"])
    check("İkinci baş",around(u("karar",noun),u("tezine",head))["nested_dat"]==[head])
    prior=pathinfo("büyük","ADJ","A_NESS",P3,INS,end="NOUN")
    current=pathinfo("büyüklük","NOUN",P3,INS)
    root=dict(stem_forms=2,verb_forms=0)
    def stronger(c,info=root,**kw):
        return strong_change(prior,current,flags(det=True,**kw),c,info)
    dat=key("ben","PRON",DAT)
    structure=environment([u("bana",dat),u("bütün",noun),target,right],2)
    check("Yönelmeli zamir",structure["prior_dat"]==[dat])
    check("Türetim ve iyelik",stronger(structure)[1]==2)
    check("Belirtme rakibi",stronger(dict(structure,prior_acc=[acc]))[1]==0)
    check("Tanıksız kök",stronger(structure,{})[1]==0)
    check("Eylem tanığı",stronger(structure,dict(root,verb_forms=3))[1]==0)
    check("Kişi olmadan",stronger(context(predicate=[pred]))[1]==0)
    check("Çift gelecek",strong_change(path(p),path(acc),flags(modifier=True),c,{})[3])
    check("Tek gelecek",not strong_change(path(p),path(acc),flags(modifier=True),dict(c,right_part=[]),{})[3])
    owned=pathinfo("üst","NOUN",P3,ACC)
    check("İleri eylem desteği",strong_change(path(p),owned,flags(clear_owner=True),around(de,cover),{})[1]==0)
    check("Yalancı emir",strong_change(path(p),owned,flags(clear_owner=True),around(de),{})[1]==1)
    def weak(a,b,raw="",ctx=None,prev=None,root=None,**kw):
        old=dict(owned=False,governs=[],distance=0,blockers=[],boundary=False,predicate=False,
                 passive=False,coord=False,infinitive=False)
        old.update(prev or {})
        return weak_change(a,b,flags(**kw),ctx or context(),old,root or {},raw)[1]
    derived=pathinfo("usta","ADJ","A_NESS",INS,end="NOUN")
    direct=pathinfo("ustalık","NOUN",INS)
    check("Edilgen sıfat-fiil",weak(derived,direct,ctx=context(passive_part=[act]),det=True)==3)
    check("Araç hâli yetersiz",weak(derived,direct,det=True)==0)
    check("Bulunma",weak(pathinfo("ağır","ADJ","A_NESS",LOC,end="NOUN"),
          pathinfo("ağırlık","NOUN",LOC),degree=True,end_of_sentence=True,base_forms=4)==2)
    vn=pathinfo("ara","VERB","VN_MA",DAT,end="NOUN")
    dest=pathinfo("arama","NOUN",DAT)
    check("Eylem adı",weak(vn,dest,prev=dict(nominal=True),det=True,base_forms=4)==1)
    check("Kök desteği",weak(vn,dest,prev=dict(nominal=True),root=root,det=True,base_forms=4)==0)
    evidence=dict(governs=[act],distance=3)
    check("Ara tamlama",weak(path(p),path(acc),ctx=context(nested_dat=[head]),prev=evidence,clear_owner=True)==3)
    check("Ara bulunma",weak(path(p),path(acc),ctx=context(first_adj=True,second_loc=True),prev=evidence,clear_owner=True)==1)
    check("Bağ engeli",weak(path(p),path(acc),ctx=context(nested_dat=[head]),
          prev=dict(evidence,blockers=[pred]),clear_owner=True)==0)
    check("Tamlayansız",weak(path(p),path(acc),ctx=context(nested_dat=[head]),prev=evidence)==0)
    adj=pathinfo("iyi","ADJ","ZERO_NOUN",PL,end="NOUN")
    plural=pathinfo("iyi","NOUN",PL)
    check("Adlaşmış sıfat",weak(plural,adj,prev=dict(boundary=True),degree=True)==2)
    check("Önceki derece",weak(plural,adj,prev=dict(boundary=True),degree=True,ctx=context(prior_degree=True))==0)
    check("Mastar ve iyelik",weak(pathinfo("iyi","NOUN",P3),pathinfo("iyi","ADJ","ZERO_NOUN",P3,end="NOUN"),
          prev=dict(infinitive=True),clear_owner=True)==2)
    check("İyelikli baş",weak(pathinfo("taklidi","ADJ"),pathinfo("taklit","NOUN",P3),
          prev=dict(predicate=True),becoming=True,clear_owner=True)==2)
    dative=pathinfo("doktor","NOUN",DAT)
    bare=pathinfo("doktora","NOUN")
    check("Tamlama başı",weak(dative,bare,"doktora",context(head_dat=[head]),dict(owned=True),det=True)==2)
    check("Tamlayan engeli",weak(dative,bare,"doktora",context(head_dat=[head]),dict(owned=True),det=True,owner=True)==0)
    check("Eksiz ad",weak(dative,bare,"doktora",prev=dict(boundary=True),full_forms=2,det=True)==2)
    check("Eksiz sıfat",weak(dative,pathinfo("kaba","ADJ"),"kaba",prev=dict(boundary=True),degree=True)==2)
    check("Edat ve bağlı ad",weak(path(p),pathinfo("kutu","NOUN"),"kutu",
          prev=dict(coord=True),left_linker=True,full_forms=3)==3)
    check("Zarf",weak(pathinfo("hale","NOUN",P2),pathinfo("halen","ADV"),"halen",
          prev=dict(passive=True),det=True)==2)
    opt=dict(key=p,axis=AXES[0],level=2,reason="örnek",shadow=False)
    check("Dar sınır",select([acc],opt,"dar39")[0]==[acc])
    check("Ortak sınır",select([acc],opt,"ek39")[0]==[p])
    check("Geniş sınır",select([acc],dict(opt,level=1),"genis39")[0]==[p])
    check("Tek mekanizma",select([acc],opt,AXES[1])[0]==[acc])
    check("Seçenek yok",select([acc],None,"ek39")[0]==[acc])
    row=dict(i=1,branch="K04.2",ek37=[p],ek38=[acc],genis38=[acc],candidates=[p,acc],
             allowed=[],facts33=dict(signals=flags(modifier=True)))
    result=decide(seq,row)
    check("Nesne bağı korunur",result["ek39"]==[acc])
    check("İhtiyat karşılaştırması",result["ihtiyat39"]==[p])
    check("İzinli yol",decide(seq,dict(row,allowed=[acc]))["ihtiyat39"]==[acc])
    check("Seçimler aynı",not decide(seq,dict(row,ek37=[acc]))["facts39"]["options"])
    rejects("Üçüncü yol",lambda:decide(seq,dict(row,ek38=[noun])))
    panel={k:[acc] for k in (*HISTORY,*NEW)}
    panel["branch"]="K04.2"
    check("Ayrılık yok",not signals(panel))
    check("Eski çoklu yol sayılmaz",not signals(dict(panel,E=[acc,p])))
    check("Çelişki tek yol olamaz",not signals(dict(panel,E=["!"])))
    check("Yeni ayrılık",signals(dict(panel,dar39=[p]))==["yeni karar ayrılığı"])
    check("Eski ayrılık",signals(dict(panel,ek37=[p]))==["önceki tek öneri ayrılığı"])
    check("İki ayrılık",len(signals(dict(panel,ek37=[p],genis39=[p])))==2)
    check("Kaynağa bağlı değil",signals(dict(panel,gold=p,question=True))==signals(panel))
    check("Başka dal",not signals(dict(panel,branch="",ek37=[p])))
    check("Çoklu aday",not signals(dict(panel,ek39=[p,acc])))
    check("Boş payda",ratio(0,0) is None)
    check("Uyum paydası",ratio(3,4)==75)
    early=["önceki tek öneri ayrılığı"]
    now=["yeni karar ayrılığı"]
    check("Ham uyuşmazlık",category("P539",now,"yanlış","multiple")=="wrong")
    check("Erteleme kaynağı düzeltmez",category("yerel",now,"yanlış","multiple")=="held_wrong")
    check("Doğruyu erteleme maliyeti",category("yerel",now,"doğru","multiple")=="held_correct")
    check("Eski karar yerelde kalır",category("yerel",early,"doğru","multiple")=="correct")
    check("Geçmiş karşılaştırması",category("geçmiş",early,"yanlış","multiple")=="held_wrong")
    check("Eksik adayı ayır",category("P539",[],"ölçülemedi","path_gap")=="gap")
    check("Etiketsiz adayı ayır",category("P539",[],"ölçülemedi","no_label")=="unknown")
    check("Çoklu öneri yanlış sayılmaz",category("yerel",[],"çoklu","multiple")=="multi")
    check("Çelişkide erteleme sayılmaz",category("geçmiş",[],"çelişki","multiple")=="clash")
    rejects("Çoklu öneriye işaret",lambda:category("yerel",now,"çoklu","multiple"))
    ref=dict(status="multiple",gold_key=acc,selector="match")
    check("Kazanım sayımı",transition([p],[acc],ref)["fixed"]==1)
    check("Kayıp sayımı",transition([acc],[p],ref)["lost"]==1)
    check("Koruma sayımı",transition([acc],[acc],ref)["retained"]==1)
    check("Farklı yanlış",transition([p],[noun],ref)["wrong_again"]==1)
    check("Puan dışı",state([acc],dict(ref,status="pos_gap"))=="ölçülemedi")
    return passed
