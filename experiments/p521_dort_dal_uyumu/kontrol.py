"""Yalnız BASLAT.cmd koşusunda çalışan yapay örnekler."""
import json
from .bag import parse, compatible, future_rivals, inspect, choose, CLASH
from .olcum import state, transition
from .hazirla import require


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,tags=(),end=None):
        return json.dumps([root,pos,[[x,"-"] for x in tags],end or pos],ensure_ascii=False,separators=(",",":"))
    def node(i,raw,keys):
        return dict(address="u/"+str(i),group=1,word=bool(keys),complete=True,joined=True,raw=raw,keys=keys)
    def sample(code,old,others,raw,left=(),right=(),allowed=(),cut=False):
        seq=[node(0,"ön",left),node(1,raw,[old,*others]),node(2,"son",right)]
        j=0 if code in ("K02.2","K04.2") else 2
        if cut:
            seq[j]["group"]=2
        return inspect(seq,1,j,code,[old],[old],allowed)
    det=key("bu","DET")
    gen=key("ağaç","NOUN",["CASE_GEN"])
    noun=key("yol","NOUN")
    poss=key("ada","NOUN",["POSS_1_SING"])
    plain=key("adam","NOUN")
    adjective=key("yeni","ADJ")
    third=key("yen","NOUN",["POSS_3_SING"])
    wrong=key("evin","NOUN",["POSS_3_SING"])
    acc=key("ev","NOUN",["POSS_3_SING","CASE_ACC"])
    k2,k4,k15,k16="K02.2","K04.2","K15.3","K16.2"
    def fit(k,b):
        return compatible(parse([k])[0],b)
    check("Tekil kişi çekimi",fit(poss,k2))
    check("Eksiz ad çekim değildir",not fit(plain,k2))
    check("Tamlanan yalın iyelik",fit(third,k4))
    check("Dış belirtme yalın sayılmaz",not fit(acc,k4))
    check("Ek sırası",not fit(key("ev","NOUN",["CASE_ACC","POSS_3_SING"]),k4))
    check("Kök türü",not fit(key("ev","VERB",["POSS_3_SING"],"NOUN"),k4))
    check("Çoğul ve iyelik",fit(key("kapı","NOUN",["NUMBER_PL","POSS_3_PLUR"]),k4))
    check("İki iyelik",not fit(key("ev","NOUN",["POSS_1_SING","POSS_3_SING"]),k4))
    check("Eksiz tür adı",sample(k2,poss,[plain],"adam",[det])["dar"]==[plain])
    check("Yüzey uyuşmazlığı",sample(k2,poss,[plain],"adım",[det])["dar"]==[poss])
    check("Belirleyici eksik",sample(k2,poss,[plain],"adam",[noun])["dar"]==[poss])
    check("Sınırı geçme",sample(k2,poss,[plain],"adam",[det],cut=True)["genis"]==[])
    check("Kişi koşulu",sample(k2,poss,[plain],"adam",[det],allowed=[poss])["dar"]==[poss])
    check("Eksiz niteleyici",sample(k4,third,[adjective],"yeni",[gen],[noun])["dar"]==[adjective])
    check("Ad başı gerek",sample(k4,third,[adjective],"yeni",[gen])["dar"]==[third])
    check("İlgi eki gerek",sample(k4,third,[adjective],"yeni",[det],[noun])["dar"]==[third])
    check("İlgi ve gövde",sample(k4,wrong,[acc],"evini",[gen])["genis"]==[acc])
    check("Kök ve dış hâl dar",sample(k4,wrong,[acc],"evini",[gen])["dar"]==[wrong])
    check("Uzak kök",sample(k4,third,[acc],"yeni",[gen])["genis"]==[third])
    ca=key("sade","ADJ",["CONV_CASINA"],"ADJ")
    adv=key("sadece","ADV")
    check("Niteleyen CA",fit(ca,k15))
    check("Zarf son türü",not fit(key("sade","ADJ",["CONV_CASINA"],"ADV"),k15))
    check("Tam zarf kökü",sample(k15,ca,[adv],"sadece",right=[noun])["dar"]==[adv])
    check("Bağsız zarf",sample(k15,ca,[adv],"sadece",right=[det])["dar"]==[ca])
    check("Türleri birleştirme",sample(k15,ca,[adv,key("sadece","ADP")],"sadece",right=[noun])["genis"]==[])
    check("Var olan niteleme",sample(k15,ca,[],"sadece",right=[noun])["genis"]==[ca])
    part=key("yap","VERB",["PART_FUT","POSS_1_SING"],"ADJ")
    pred=key("yap","VERB",["TAM_FUT","AGR_1_SING"])
    other=key("yap","VERB",["TAM_FUT","AGR_2_SING"])
    alt=key("yap","VERB",["PART_FUT","POSS_1_SING"],"NOUN")
    pron=key("o","PRON",["CASE_ACC"])
    check("Gelecek sıfat-fiili",fit(part,k16))
    check("Gelecek çekimi",not fit(pred,k16))
    check("Gelecek adlaşması",not fit(alt,k16))
    check("Aynı gövdede kişi",sample(k16,part,[pred],"yapacağım",right=[noun,pron])["dar"]==[pred])
    check("Kişi uyuşmazlığı",sample(k16,part,[other],"yapacağım",right=[noun,pron])["dar"]==[part])
    check("Güçlü baş",sample(k16,part,[pred],"yapacağım",right=[noun])["genis"]==[part])
    check("Gelecek ad rakibi",sample(k16,part,[alt],"yapacağım",right=[noun,adv])["genis"]==[alt])
    check("Ara zincir uyuşmazlığı",not future_rivals(parse([part])[0],parse([key("yap","VERB",
          ["VOICE_PASS","TAM_FUT","AGR_1_SING"])]))[0])
    check("Farklı fiil",not future_rivals(parse([part])[0],parse([key("al","VERB",["TAM_FUT","AGR_1_SING"])]))[0])
    a=dict(level=2,options=[plain])
    b=dict(level=1,options=[plain])
    check("Çelişki zorlanmaz",choose(CLASH,[a],[],1)==["!"])
    check("Boş öneri",choose([],[],[],1)==[])
    check("Ortak rakip",choose([poss,third],[a,b],[],1)==[plain])
    check("Yetersiz uzlaşı",choose([poss,third],[a,b],[],2)==[poss,third])
    check("İki rakip",choose([poss,third],[a,dict(level=2,options=[noun])],[],1)==[poss,third])
    ref=dict(gold_key=plain,status="multiple",selector="match")
    check("Doğrudan düzelen",transition([poss],[plain],ref)["fixed"]==1)
    check("Erteleme düzeltme sayılmaz",not transition([poss],[],ref)["fixed"])
    check("Yanlıştan sessizliğe",transition([poss],[],ref)["deferred"]==1)
    check("Doğru kaybı",transition([plain],[],ref)["lost_to_silent"]==1)
    check("Önceki seçiciye yeni risk",transition([plain],[poss],ref)["new_harm"]==1)
    check("Çokludan tek doğru",transition([plain,poss],[plain],ref)["multi_correct"]==1)
    check("Çoklu destek kaybı",transition([plain,poss],[third],ref)["multi_missed"]==1)
    check("Aday eksikliği",state([poss],dict(ref,status="path_gap"))=="ölçülemedi")
    check("Çelişki ayrı",state(["!"],ref)=="çelişki")
    return passed
