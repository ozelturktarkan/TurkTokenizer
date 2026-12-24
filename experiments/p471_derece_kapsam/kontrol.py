"""Dört dal ve önceki bağlar için yapay karşıtlıklar. Yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .koruma import extend
from experiments.p470_kosul_birlesik_yuklem.bag import inspect as inspect470
from .hazirla import require


def tests():
    rules, passed = Rules(), []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def seq(words, cut=None):
        return [dict(address=f"x/{i}",raw=w,word=bool(keys),aligned=True,keys=keys,complete=bool(keys),
                     group=int(cut is not None and i>=cut)) for i,(w,*keys) in enumerate(words)]
    def run(words,i=0,cut=None):
        return inspect(seq(words,cut),i,rules)
    def role(*args,**kw):
        return run(*args,**kw)["branch"]
    degree = ("çok",key("çok","ADV"),key("çok","ADJ"))
    adj = ("açık",key("açık","ADJ"))
    adj2 = ("sakin",key("sakin","ADJ"))
    verb = ("güldü",key("gül","VERB","TAM_PAST","AGR_3_SING"))
    noun = ("dans",key("dans","NOUN"))
    act = ("etti",key("et","VERB","TAM_PAST","AGR_3_SING"))
    and_ = ("ve",key("ve","CONJ"))
    period = (".",)
    comma = (",",)
    x = run([degree,adj])
    check("K01.2 · özellik",x["kind"]=="özellik" and x["supported"]==[degree[1]])
    check("K01.2 · eylem",run([degree,verb])["kind"]=="eylem")
    check("K01.2 · birleşik",run([degree,noun,act])["anchors"]==["x/1","x/2"])
    check("K01.2 · miktar",role([degree,("şey",key("şey","NOUN")),verb]) is None)
    check("K01.2 · ad",role([degree,noun]) is None)
    check("K01.2 · kesinti",role([degree,comma,adj]) is None)
    check("K01.2 · ayrı grup",role([degree,adj],cut=1) is None)
    abl = ("yazmaktan",key("yaz","VERB","INF_MAK","CASE_ABL",end="NOUN"))
    inf = ("okumak",key("oku","VERB","INF_MAK",end="NOUN"))
    con = ("okurken",key("oku","VERB","TAM_AOR","CONV_KEN",end="ADV"))
    x = run([abl,degree,inf],1)
    check("K01.3 · iki mastar",x["branch"]=="K01.3" and x["anchors"]==["x/0","x/2"])
    check("K01.3 · ilişki",x["supported"]==[] and x["kept"]==list(degree[1:]))
    check("K01.3 · ikinci zarf-fiil",role([abl,degree,noun,con],1)=="K01.3")
    check("K01.3 · salt ayrılma",role([abl,degree,verb],1)=="K01.2")
    check("K01.3 · sınır",role([abl,degree,noun,period,con],1) is None)
    check("K01.3 · öbek",role([abl,degree,inf],1,1) is None)
    equ = ("olabildiğince",key("ol","VERB","ABILITY","PART_DIK","POSS_3_SING","CASE_EQU",end="NOUN"))
    plain = ("olduğunca",key("ol","VERB","PART_DIK","POSS_3_SING","CASE_EQU",end="NOUN"))
    possible = ("mümkün",key("mümkün","ADJ"))
    check("K15.4 · yeterlik",role([equ,adj])=="K15.4")
    check("K15.4 · olanak",role([possible,plain,adj],1)=="K15.4")
    check("K15.4 · eksik ölçü",role([plain,adj]) is None)
    check("K15.4 · salt ek",role([("bizce",key("biz","PRON","CASE_EQU")),adj]) is None)
    check("K15.4 · tarz",role([("sessizce",key("sessiz","ADJ","DERIV_MANNER_CA",end="ADV")),verb]) is None)
    check("K15.4 · işlev",role([equ,noun]) is None)
    check("K15.4 · ayrı grup",role([equ,adj],cut=1) is None)
    other = ("öyle",key("öyle","ADV"))
    pair = [degree,adj,and_,other,adj2]
    x = run(pair)
    check("K18.3 · iki baş",x["branch"]=="K18.3" and x["anchors"]==["x/1","x/3","x/4"])
    check("K18.3 · ilişki",x["supported"]==[])
    check("K18.3 · tek derece",role([degree,adj,and_,adj2])=="K01.2")
    check("K18.3 · ayrı öbek",role(pair,cut=3)=="K01.2")
    check("K18.3 · baş eksik",role(pair[:-1])=="K01.2")
    check("K18.3 · ikinci baş ad",role(pair[:-1]+[noun])=="K01.2")
    check("K18.3 · ara eylem",role([degree,adj,verb,and_,other,adj2])=="K18.3")
    check("K18.3 · ara nokta",role([degree,adj,period,and_,other,adj2])=="K01.2")
    def retry(words,i):
        s = seq(words)
        return extend(s,i,inspect470(s,i,rules),rules)
    aux = ("kalırlar",key("kal","VERB","TAM_AOR","AGR_3_PLUR"),
           key("kal","VERB","PART_AOR","A_MAKE","TAM_AOR","AGR_3_SING"))
    marker = ("zorunda",key("zor","NOUN","POSS_3_SING","CASE_LOC"))
    check("P470 · çoğul",retry([inf,marker,aux],1)["person"]=="3_PLUR")
    check("P470 · mastar eksik",retry([noun,marker,aux],1)["branch"] is None)
    ken = ("ederken",key("et","VERB","TAM_AOR","CONV_KEN",end="ADV"))
    dat = ("evinize",key("ev","NOUN","POSS_2_PLUR","CASE_DAT"))
    cmd = ("dönün",key("dön","VERB","TAM_IMP","AGR_2_PLUR"))
    ip = ("gidip",key("git","VERB","CONV_IP",end="ADV"))
    check("P470 · emir",retry([noun,ken,dat,cmd],1)["branch"]=="K10.2")
    check("P470 · emir tek başına",retry([noun,ken,cmd],1)["branch"] is None)
    check("P470 · arada eylem",retry([dat,ip,noun,ken],3)["branch"]=="K10.2")
    check("P470 · dönem sınırı",retry([dat,period,noun,ken],3)["branch"] is None)
    cond = ("olsa",key("ol","VERB","TAM_COND","AGR_3_SING"))
    check("P470 · ödünleme",retry([cond,("dahi",key("dahi","CONJ")),verb],0)["kind"]=="ödünleme")
    exists = ("varsa",key("var","ADJ","COP_COND","AGR_3_SING",end="VERB"),key("var","VERB","TAM_COND","AGR_3_SING"))
    check("P470 · ek-fiil",retry([exists,verb],0)["branch"] is None)
    return passed
