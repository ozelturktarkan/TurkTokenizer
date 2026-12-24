"""Yalnız BASLAT.cmd içinden yürütülen yapay sınamalar."""
import json
from .bag import BASE, MODES, NEW, witnesses, right_info, root_check, link_check, resolve, decide
from .hazirla import require
from .olcum import state, transition
from experiments.p521_dort_dal_uyumu.bag import parse


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def u(raw,*keys):
        return dict(raw=raw,keys=keys,joined=True,group=1,word=bool(keys),complete=bool(keys))
    def noun(raw,root,*tags):
        return u(raw,key(root,"NOUN",*tags))


    def verb(root,tag="TAM_PAST"):
        return key(root,"VERB",tag,"AGR_3_SING")
    def nominal(root,*tags):
        return key(root,"VERB",*tags,end="NOUN")
    def signals(**values):
        s=dict(owner=False,det=False,degree=False,head=False,compound=False,becoming=False,
               through=False,clause=False,linker=False,left_linker=False,left_gen=False,
               end_of_sentence=False,postpositional=False,next_pronoun=False,left_object=False,
               adjective=False,predicate=False,base_forms=0,full_forms=0)
        return {**s,**values}
    def context(**values):
        c=dict(contrast=False,marked=False,forms=[],direct=[],negative=False,quantified=False)
        return {**c,**values}
    def path(k):
        return parse([k])[0]
    def rc(a,b,forms=0,idx=({},{}),support=None,ctx=None,raw="hedef",**kw):
        return root_check(path(a),path(b),signals(base_forms=forms,**kw),ctx or context(),
                          support or {},idx,raw)["level"]
    def lc(a,b,mode,ctx=None,**kw):
        return link_check(path(a),dict(mode=mode,key=b),signals(**kw),ctx or context())[0]

    check("Koşullar",len(set(MODES))==7 and len(NEW)==4 and BASE=="ekli33")
    lex={"yazdı":[verb("yaz")],"yazar":[verb("yaz","TAM_AOR"),key("yazar","NOUN")],
         "geldi":[verb("gel"),verb("gel")],"bak":[verb("bak","TAM_IMP")],
         "döndü":[verb("dön"),verb("dö")],"güldü":[verb("gül")],"GÜLDÜ":[verb("gül")]}
    idx=witnesses(lex)
    check("Bağımsız fiil",idx[0]["yaz"]=={"yazdı"})
    check("Tekrarlı yol",idx[0]["gel"]=={"geldi"})
    check("Büyük harf tekrarı",idx[0]["gül"]=={"güldü"})
    check("Karışık kök",not {"dön","dö"}&set(idx[0]))
    check("Emir kanıt sayılmaz","bak" not in idx[0])
    check("Yalın tür",idx[1]["yazar"]=={"NOUN"})
    acc="CASE_ACC"
    p3="POSS_3_SING"
    ma="VN_MA"
    nounma=key("yazma","NOUN",acc)
    vn=nominal("yaz",ma,acc)
    check("Fiil tanığı bulunmadı",rc(nounma,vn,5)==2)
    check("Az ad çekimi",rc(nounma,vn,2)==1)
    check("Yetersiz ad çekimi",rc(nounma,vn,1)==0)
    check("Fiil kanıtı",rc(nounma,vn,5,idx)==0)
    check("Hedef kendini doğrulamaz",rc(nounma,vn,5,idx,raw="YAZDI")==2)
    check("Solda nesne",rc(nounma,vn,5,left_object=True)==0)
    check("Solda tamlayan",rc(nounma,vn,5,owner=True)==0)
    check("Sınırlı çekim ve yüklem",rc(nounma,vn,5,idx,predicate=True)==1)
    check("İki farklı tanık",rc(nounma,vn,5,({"yaz":{"yazmış","yazdı"}},{}),predicate=True)==0)
    ins=key("çıkış","NOUN","CASE_INS")
    voice=nominal("çık","VN_IS","CASE_INS")
    check("Kalıplaşmış araç",rc(ins,voice,1,ctx=context(contrast=True))==2)
    check("Araç tek başına",rc(ins,voice,1)==0)
    adj=key("güzel","ADJ","A_NESS","CASE_LOC",end="NOUN")
    ness=key("güzellik","NOUN","CASE_LOC")
    check("Aynı seçim",rc(ness,ness,6)==0)
    check("Sıfata ad rakibi",rc(ness,adj,5,support={"güzel":3})==2)
    check("Yalın ad desteği",rc(ness,adj,4,({},{"güzel":{"NOUN"}}))==1)
    check("Sıfat derecesi",rc(ness,adj,6,support={"güzel":4},degree=True)==0)
    check("Ad rakibi yok",rc(ness,adj,5)==0)
    pl=key("baş","NOUN","NUMBER_PL")
    fut=verb("başla","TAM_AOR")
    check("Çoğul korunur",rc(pl,fut,4)==2)
    check("Nesne varsa geniş zaman",rc(pl,fut,4,left_object=True)==0)
    target=noun("kitabı","kitap",p3)
    bare=target["keys"][0]
    obj=key("kitap","NOUN",acc)
    direct=key("okuma","NOUN",p3,acc)
    marked=nominal("oku",ma,p3,acc)
    right=u("okumasını",direct,marked)
    def rightctx(*words,**kw):
        return right_info([target,*words],0,signals(**kw))
    strong=rightctx(right)
    check("Aynı yolda iyelik ve dış hâl",strong["marked"])
    check("Sağda ad ve eylem adı",strong["direct"]==["okuma"] and strong["forms"]==[ma])
    check("İki farklı adayı birleştirme",not rightctx(u("biçim",nominal("oku",ma,p3),direct))["marked"])
    check("Edilgen engeli",not rightctx(u("okunması",nominal("oku","VOICE_PASS",ma,p3)))["forms"])
    check("Kişi ayrımı",not rightctx(u("okumam",nominal("oku",ma,"POSS_1_SING")))["forms"])
    check("Noktalama engeli",not rightctx(u(","),right)["forms"])
    check("Öbek sınırı",not rightctx(dict(right,group=2))["forms"])
    check("Bağlaç engeli",not rightctx(u("ve",key("ve","CCONJ")),right)["forms"])
    check("Araya zarf girmesi",rightctx(u("hemen",key("hemen","ADV")),right,through=True)["offset"]==2)
    neg=rightctx(u("bilmediği",nominal("bil","POLARITY_NEG","PART_DIK",p3)))
    check("Olumsuz fiilimsi",neg["negative"])
    check("Olumsuzluk farklı yolda",not rightctx(u("biçim",nominal("bil","PART_DIK",p3),
           nominal("bil","POLARITY_NEG",ma,p3)))["negative"])
    def hal(ctx,**kw):
        return lc(bare,obj,"hal33",ctx,**{"owner":True,"clause":True,**kw})
    check("Dış hâl ve ad rakibi",hal(strong)==2)
    check("Sağ baş rakipsiz",hal(context(forms=[ma]))==1)
    check("Rakip varken dış hâl yok",hal(context(forms=[ma],direct=["okuma"]))==0)
    check("Tamlayan yok",hal(strong,owner=False)==0)
    check("Edat engeli",hal(strong,left_linker=True)==0)
    check("Uzak bağ",hal(strong,through=True,clause=False)==0)
    check("Geniş zaman sıfat-fiili",hal(context(forms=["PART_AOR"]))==0)
    check("Olumsuz yüklem desteği",hal(neg)==1)
    check("Olumlu tek sıfat-fiil",hal(context(forms=["PART_DIK"]))==0)
    alt=key("yazı","NOUN")
    old=key("yaz","NOUN",p3)
    check("İyelikli baş ve çekim çeşitliliği",lc(old,alt,"eksiz33",compound=True,full_forms=4,base_forms=2)==2)
    check("Desteksiz eksiz ad",lc(old,alt,"eksiz33",compound=True,det=True,base_forms=5)==0)
    check("Belirleyici ve eylem adı",lc(old,nominal("ara",ma),"tur33",det=True)==2)
    check("Uzak tamlayan engeli",lc(old,nominal("ara",ma),"tur33",det=True,left_gen=True)==0)
    zero=key("zor","ADJ","ZERO_NOUN","CASE_LOC",end="NOUN")
    check("Derece ve adlaşma",lc(old,zero,"tur33",degree=True)==2)
    check("Nicelik ve derece ayrımı",lc(old,zero,"tur33",context(quantified=True),degree=True)==0)
    check("Ön sıfat",lc(key("an","NOUN","CASE_DAT"),key("ana","ADJ"),"eksiz33",
          head=True,det=True,base_forms=3)==2)
    check("Kişi zamiri",lc(old,key("ben","PRON",acc),"tur33",predicate=True)==2)
    check("Eylem adı tek başına yok",lc(old,nominal("ara",ma),"tur33")==0)
    def combine(k="ek34",level=1,links=(),stem=vn):
        return resolve([nounma],[stem],dict(level=level,reason="ad"),list(links),k)
    strongvote=dict(level=2,reason="bağ",key=obj)
    weakvote=dict(level=1,reason="bağ",key=bare)
    check("Yalnız kök",combine("kok34",links=[strongvote])[0]==[nounma])
    check("Yalnız bağ ekli kökü korur",combine("bag34",links=[strongvote])[1]["blocked"])
    check("Zayıf kök dar koşulda yok",combine("dar34")[0]==[vn])
    check("Güçlü kök dar koşulda",combine("dar34",2)[0]==[nounma])
    check("Ekli kök sabit",combine(level=0,links=[strongvote])[0]==[vn])
    check("Bağ gücü",combine(links=[weakvote,strongvote],stem=nounma)[0]==[obj])
    check("Eşit iki rakip",combine(links=[dict(weakvote,level=2),strongvote],stem=nounma)[1]["tied"])
    check("Yol sırası",combine(links=[weakvote,strongvote])==combine(links=[strongvote,weakvote]))
    check("Yalnız güçsüz bağ",combine("dar34",links=[weakvote],stem=nounma)[0]==[nounma])
    dec=decide([target,right],0,[bare],[bare],dict(signals=signals(owner=True,clause=True),
                votes=[dict(key=obj,mode="hal33")]),{},({},{}))
    check("Bağ uçtan uca",dec["ek34"]==dec["dar34"]==dec["bag34"]==[obj] and dec["kok34"]==[bare])
    check("Karar izleri",set(dec["rule34"])==set(NEW) and dec["facts34"]["context"]["marked"])
    ref=dict(status="multiple",gold_key=obj,selector="match")
    check("Kazanım",transition([bare],[obj],ref)["fixed"]==1)
    check("Kayıp",transition([obj],[bare],ref)["lost"]==1)
    check("Başka yanlış",transition([bare],[vn],ref)["wrong_again"]==1)
    check("Koruma",transition([obj],[obj],ref)["retained"]==1)
    check("Puan dışı",state([obj],dict(ref,status="pos_gap"))=="ölçülemedi")
    return passed
