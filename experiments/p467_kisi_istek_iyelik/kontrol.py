"""Yalnız kullanıcı koşusundaki yapay sınamalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .arayuz import revised
from .hazirla import require


def tests():
    rules = Rules()
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(raw,kind,*tags,end=None):
        return json.dumps([raw,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def seq(*args):
        start,units = 0,[]
        for i,(word,*keys) in enumerate(args):
            units.append(dict(address=f"sample/{i}",raw=word,keys=keys,group=0,word=word!=".",
                              complete=True,start=start,end=start+len(word)))
            start += len(word)+1
        return units
    def role(units, pairs=()):
        return inspect(units,len(units)-1,pairs,rules)["branch"]
    sen = key("sen","PRON","CASE_GEN")
    ben = key("ben","PRON","CASE_GEN")
    subject = ("Ben",key("ben","PRON"))
    first = key("ev","NOUN","POSS_1_SING")
    second = key("ev","NOUN","POSS_2_SING")
    gen = key("ev","NOUN","CASE_GEN")
    cop = key("usta","NOUN","COP_PRESENT","AGR_1_SING",end="VERB")
    opt = key("git","VERB","TAM_OPT","AGR_1_SING")
    v = seq(("senin",sen),("evin",second,gen))
    pair = [[0,1,sen,second]]
    check("K05.5 · açık sahip",role(v,pair)=="K05.5")
    check("K05.5 · ilgi rakibi",inspect(v,1,pair,rules)["supported"]==[second])
    check("K05.5 · kanıtsız baş",role(v) is None)
    check("K05.5 · kişi uyuşmazlığı",role(seq(("senin",sen),("evim",first)),[[0,1,sen,first]]) is None)
    check("K05.5 · sınır",role(seq(("senin",sen),(".",),("evin",second)),[[0,2,sen,second]]) is None)
    q = seq(("benim",ben),("evim",first,cop))
    check("K09.5 · birinci kişi",role(q,[[0,1,ben,first]])=="K09.5")
    check("K09.5 · zamir eksik",role(q,[[0,1,sen,first]]) is None)
    check("K09.5 · ek fiil ayrı",inspect(q,1,[[0,1,ben,first]],rules)["supported"]==[first])
    check("K09.5 · yalın ben",role(seq(subject,("evim",first))) is None)
    pred = ("ustayım",cop,first)
    check("K09.2 · özne ve yüklem",role(seq(subject,pred))=="K09.2")
    check("K09.2 · ilgi özne değil",role(seq(("benim",ben),pred)) is None)
    check("K09.2 · tümce sonu",role(seq(subject,(".",),pred)) is None)
    check("K09.2 · yanlış kişi",role(seq(subject,("ustasın",key("usta","NOUN","COP_PRESENT","AGR_2_SING",end="VERB")))) is None)
    check("K09.2 · istek rakibi",role(seq(subject,("deneme",opt,cop))) is None)
    ask = ("nasıl",key("nasıl","ADV"))
    check("K09.1 · soru",role(seq(ask,("gideyim",opt)))=="K09.1")
    check("K09.1 · olumsuz",role(seq(("gitmeyeyim",key("git","VERB","POLARITY_NEG","TAM_OPT","AGR_1_SING"))))=="K09.1")
    check("K09.1 · salt biçim",role(seq(("gideyim",opt))) is None)
    check("K09.1 · farklı kişi",role(seq(ask,("gidesin",key("git","VERB","TAM_OPT","AGR_2_SING")))) is None)
    check("K09.1 · karışık anahtar",role(seq(ask,("git",key("git","VERB","TAM_OPT"),key("git","VERB","AGR_1_SING")))) is None)
    check("K09.1 · nesne yanında eksiz ad",role(seq(("işi",key("iş","NOUN","CASE_ACC")),
          ("deneyim",opt,key("deneyim","NOUN")))) is None)
    a = ("Ağ",key("ağ","NOUN"))
    loc = ("İzleyicisi’nde",)
    inf = ("çalıştırılmak",key("çalıştır","VERB","VOICE_PASS","INF_MAK",end="NOUN"))
    adp = ("üzere",key("üzere","ADP"))
    def old(seq,link=None):
        return revised(seq,1,dict(relation=link),rules)
    check("K07.2 · edilgen mastar",old(seq(a,loc,inf,adp))["anchor"]=="sample/2")
    check("K07.2 · ilgeç yok",old(seq(a,loc,inf)) is None)
    check("K07.2 · edilgenlik yok",old(seq(a,loc,("koşmak",key("koş","VERB","INF_MAK",end="NOUN")),adp)) is None)
    owner = ("İzleyicisi’nin",)
    obj = ("verileri",key("veri","NOUN","NUMBER_PL","CASE_ACC"))
    head = ("yazmasını",key("yaz","VERB","VN_MA","POSS_3_SING","CASE_ACC",end="NOUN"))
    link = dict(branch="K07.3",anchor="sample/2",anchor_keys=[key("ver","VERB","VN_GI","POSS_3_SING",end="NOUN")])
    check("K07.3 · nesne ve eylem adı",old(seq(a,owner,obj,head),link)["anchor"]=="sample/3")
    check("K07.3 · nesne yok",old(seq(a,owner,a,head),link)==link)
    check("K07.3 · önceki açık baş",old(seq(a,owner,obj,head),dict(link,anchor_keys=[head[1]]))["anchor"]=="sample/2")
    check("K07.3 · arada sınır",old(seq(a,owner,obj,(".",),head),link)==link)
    return passed
