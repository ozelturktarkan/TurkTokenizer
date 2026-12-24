"""Yapay denetimleri yalnız kullanıcı koşusu başlatır."""
import json
from .bag import REASONS, MODES, PERSON, active_rule, decide
from .hazirla import require
from .olcum import cell, state, transition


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
    def paths(code,root="yaz",voice=()):
        tags=(*voice,"PART_FUT",PERSON[code])
        base=key(root,"VERB",*tags,end="ADJ")
        current=(key(root,"VERB",*voice,"TAM_FUT","AGR_1_SING") if code=="birinci" else
                 key(root,"VERB",*tags,end="NOUN"))
        return base,current
    def sample(code,*right,left=(),root="yaz",voice=(),reverse=False,force=None,allowed=()):
        old,new=paths(code,root,voice)
        keys=[old,new]
        if force is not None:
            new=force
            keys.append(new)
        seq=[*left,u("hedef",*(keys[::-1] if reverse else keys)),*right]
        return decide(seq,len(left),code,[old],[new],list(allowed))
    def level(r):
        return r["rule30"]["level"]
    def rejected(call):
        try:
            call()
        except ValueError:
            return True
        return False

    third="POSS_3_SING"
    old,new=paths("tamlayan")
    def rule(code):
        return dict(selected=True,reason=REASONS[code])
    check("Dört gerekçe",len(set(REASONS.values()))==4)
    check("Kural seçimi",all(active_rule(rule(c),[old],[new])==c for c in REASONS))
    check("Kural yok",not active_rule(None,[old],[new]))
    check("Seçilmemiş",not active_rule(dict(rule("tamlayan"),selected=False),[old],[new]))
    check("Diğer gerekçe",not active_rule(dict(selected=True,reason="başka"),[old],[new]))
    check("Sabit yol",not active_rule(rule("birinci"),[old],[old]))
    check("Dış kural",rejected(lambda:decide([],0,"bilinmeyen",[old],[new],[])))
    check("Eksik aday",rejected(lambda:decide([u("söz",new)],0,"tamlayan",[old],[new],[])))
    check("Farklı kişi",rejected(lambda:sample("tamlayan",force=paths("çoğul")[1])))
    check("Farklı kök",rejected(lambda:sample("tamlayan",force=paths("tamlayan","çiz")[1])))
    check("Çatı farkı",rejected(lambda:sample("birinci",force=paths("birinci","yaz",("VOICE_PASS",))[1])))
    check("İzin verilmeyen seçenek",rejected(lambda:sample("tamlayan",allowed=[new])))
    check("Aynı gövde",level(sample("birinci",voice=("ABILITY",)))==0)
    check("Farklı kökte aynı yapı",level(sample("çoğul",root="çiz"))==0)

    poss=noun("adı","ad",third)
    owned_acc=noun("adını","ad",third,"CASE_ACC")
    acc=noun("metni","metin","CASE_ACC")
    gen=noun("metnin","metin","CASE_GEN")
    owner=noun("metninin","metin",third,"CASE_GEN")
    items=noun("kitapların","kitap","NUMBER_PL","CASE_GEN")
    head=noun("kitap","kitap")
    dat=noun("eve","ev","CASE_DAT")
    verb=u("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    passive=u("okundu",key("oku","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING"))
    imperative=u("oku",key("oku","VERB","TAM_IMP","AGR_2_SING"))
    inf=u("okumak",key("oku","VERB","INF_MAK",end="NOUN"))
    event=u("okuma",key("oku","VERB","VN_MA",end="NOUN"))
    obj=u("okumasını",key("oku","VERB","VN_MA",third,"CASE_ACC",end="NOUN"))
    participle=u("okuyacağını",key("oku","VERB","PART_FUT",third,"CASE_ACC",end="NOUN"))
    conj=u("ve",key("ve","CONJ"))
    stop=u(".")
    post=u("için",key("için","ADP"),key("iç","NOUN","CASE_GEN"))
    degree=u("daha",key("daha","ADV"),key("daha","NOUN"))
    det=u("birçok",key("birçok","DET"))
    adj=u("uzun",key("uzun","ADJ"))
    def third_case(*right,left=()):
        return sample("tamlayan",*right,left=left)
    joined=third_case(head,owned_acc,verb)
    check("Tam ad öbeği",level(joined)==2)
    check("Dar ve ek",joined["dar30"]==joined["ek30"]==[old])
    check("İki kapalı karşılaştırma",joined["iki30"]==[new])
    check("Dört kapalı karşılaştırma",joined["kapali30"]==[old])
    check("Hâl yok",level(third_case(head,poss,verb))==0)
    check("İyelik yok",level(third_case(head,acc,verb))==0)
    check("Tamlayan eki",level(third_case(gen,owned_acc,verb))==0)
    check("Yüklem yok",level(third_case(head,owned_acc))==0)
    check("Emir yüklem sayılmaz",level(third_case(head,owned_acc,imperative))==0)
    check("Özgün kanıt",joined["facts30"]["proof"]["second_poss_acc"]==list(owned_acc["keys"]))
    split=u("adını",key("ad","NOUN",third),key("ad","NOUN","CASE_ACC"))
    check("Ayrı adaylarda iyelik ve hâl",level(third_case(head,split,verb))==0)
    reversed_case=noun("adını","ad","CASE_ACC",third)
    check("Ek sırası",level(third_case(head,reversed_case,verb))==0)
    check("İkinci kişi iyeliği",level(third_case(head,noun("adını","ad","POSS_2_SING","CASE_ACC"),verb))==0)
    check("İlgeç ve mastar",level(third_case(event,owned_acc,verb,left=[inf,post]))==2)
    check("Mastar eksik",level(third_case(event,owned_acc,verb,left=[post]))==0)
    check("İlgeç yolu yok",level(third_case(event,owned_acc,verb,left=[inf,noun("için","iç","CASE_GEN")]))==0)
    check("Ad köklü eylem adı",level(third_case(u("düzenleme",key("düzen","NOUN","MAKE","VN_MA",end="NOUN")),
          owned_acc,verb,left=[inf,post]))==2)
    check("Belirtme ve edilgen",level(third_case(head,passive,left=[acc]))==1)
    check("Etken yüklem",level(third_case(head,verb,left=[acc]))==0)
    check("Solda nesne yok",level(third_case(head,passive))==0)
    check("Yönelme ve yüklem",level(third_case(dat,verb,left=[owner]))==1)
    check("Yalın ilgi",level(third_case(dat,verb,left=[gen]))==0)
    check("İyelik ve ilgi ayrı",level(third_case(dat,verb,left=[u("evinin",*poss["keys"],*gen["keys"])]))==0)
    weak=third_case(dat,verb,left=[owner])
    check("Ek kararın sınırı",weak["dar30"]==[new] and weak["ek30"]==[old])
    check("Aday sırasından bağımsız",sample("tamlayan",head,owned_acc,verb,reverse=True)==joined)
    check("İzinli adaylar",sample("tamlayan",head,owned_acc,verb,allowed=[old,new])==joined)
    check("Çoğul ilgi ve iyelik",level(sample("çoğul",items,poss,event))==2)
    check("Çoğul ilgi eksik",level(sample("çoğul",gen,poss,event))==0)
    check("Çoğul iyelik eksik",level(sample("çoğul",items,head,event))==0)
    check("Ayrı çoğul ve ilgi",level(sample("çoğul",u("kitapların",key("kitap","NOUN","NUMBER_PL"),
          key("kitap","NOUN","CASE_GEN")),poss))==0)
    check("Üçüncü çoğul iyelik",level(sample("çoğul",items,noun("adları","ad","POSS_3_PLUR")))==2)
    check("Mastar ve iki nesne",level(sample("mastar",acc,inf,left=[obj]))==2)
    check("Sıradan ad nesnesi",level(sample("mastar",acc,inf,left=[acc]))==0)
    check("Sağda mastar yok",level(sample("mastar",acc,verb,left=[obj]))==0)
    check("Solda fiilimsi hâli yok",level(sample("mastar",acc,inf,left=[event]))==0)
    check("İki gerekçe kapalı",all(sample(k)["iki30"]==[paths(k)[0]] for k in ("mastar","çoğul")))
    check("İki gerekçe açık",all(sample(k)["iki30"]==[paths(k)[1]] for k in ("birinci","tamlayan")))
    check("Derece ve belirleyici",level(sample("birinci",degree,det,head,participle,verb))==2)
    check("Derece ve sıfat",level(sample("birinci",degree,adj,head,obj,verb))==2)
    check("Derece eksik",level(sample("birinci",head,det,head,participle,verb))==0)
    check("Ara nesne eksik",level(sample("birinci",degree,det,head,event,verb))==0)
    check("Beş sözcüklük sınır",level(sample("birinci",degree,det,head,obj,adj,verb))==0)
    check("Son yüklem eksik",level(sample("birinci",degree,det,head,obj))==0)
    check("Bağlaç sınırı",level(third_case(head,conj,owned_acc,verb))==0)
    check("Noktalama sınırı",level(third_case(head,stop,owned_acc,verb))==0)
    check("Grup sınırı",level(third_case(head,owned_acc,dict(verb,group=2)))==0)
    check("Kopuk öbek",level(third_case(head,dict(owned_acc,joined=False),verb))==0)
    check("Sol bağlaç",level(third_case(dat,verb,left=[owner,conj]))==0)
    check("Sabit karar",all(sample("birinci")[k]==[paths("birinci")[1]] for k in MODES[2:]))
    ref=dict(status="multiple",gold_key=old,selector="match")
    check("Geri kazanım",transition([new],[old],ref)["fixed"]==1)
    check("Kayıp",transition([old],[new],ref)["lost"]==1)
    check("Ölçüm dışı",state([old],dict(ref,status="root_gap"))=="ölçülemedi")
    check("Boş seçici",cell(None)=="None")
    return passed
