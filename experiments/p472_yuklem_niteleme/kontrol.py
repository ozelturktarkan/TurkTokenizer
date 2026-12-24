"""Dört dal ve önceki bağlar için yapay karşıtlıklar. Yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .koruma import extend
from experiments.p471_derece_kapsam.bag import inspect as inspect471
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
    noun = ("ürün",key("ürün","NOUN"))
    adj = ("yeni",key("yeni","ADJ"))
    det = ("bir",key("bir","DET"))
    conj = ("ve",key("ve","CONJ"))
    gap = (",",)
    period = (".",)
    finite = key("gel","VERB","TAM_FUT","AGR_3_SING")
    attr = key("gel","VERB","PART_FUT",end="ADJ")
    future = ("gelecek",finite,attr)
    x = run([noun,future,period],1)
    check("K16.1 · yargı",x["supported"]==[finite] and x["kind"]=="cümle sonu")
    check("K16.1 · soru",run([noun,future,("mi",key("mi","PART")),("?",)],1)["kind"]=="soru")
    check("K16.1 · başlık",run([("ÜRÜN",noun[1]),("GELECEK",finite),("Yeni",adj[1]),("Gün",noun[1])],1)["kind"]=="başlık")
    like = ("gibi",key("gibi","ADP"))
    seem = ("görünüyor",key("görün","VERB","TAM_PROG1","AGR_3_SING"))
    check("K16.1 · görünüş",run([noun,future,like,seem],1)["anchor"]=="x/3")
    check("K16.1 · nokta sonrası",role([noun,period,future],2) is None)
    check("K16.1 · soru kapsamı",role([noun,future,("mi",key("mi","PART")),period],1) is None)
    check("K16.1 · öbek dışı",role([noun,future],1,1) is None)
    check("K16.2 · eylem rakibi",run([future,noun])["supported"]==[attr])
    check("K16.2 · ara sıfat",run([future,adj,noun])["anchor"]=="x/2")
    check("K16.2 · ölçü",run([future,("20",),det,noun])["anchor"]=="x/3")
    check("K16.2 · parantez",run([("(",),conj,future,(")",),det,noun],2)["anchor"]=="x/5")
    check("K16.2 · tek taraflı",role([future,(")",),noun]) is None)
    check("K16.2 · kopuk ad",role([future,gap,noun]) is None)
    gen = ("ürünün",key("ürün","NOUN","CASE_GEN"))
    n = key("gel","VERB","PART_FUT","POSS_3_SING",end="NOUN")
    a = key("gel","VERB","PART_FUT","POSS_3_SING",end="ADJ")
    poss = ("geleceği",n,a)
    idea = ("beklentisi",key("beklenti","NOUN","POSS_3_SING"))
    x = run([gen,poss,idea],1)
    check("K16.3 · içerik",x["branch"]=="K16.3" and x["anchor"]=="x/2" and x["owner"]=="x/0")
    check("K16.3 · tek yol",x["supported"]==[n] and x["kept"]==[n,a])
    check("K16.3 · oran",run([gen,("8",),("-",),("9",),poss,idea],4)["owner"]=="x/0")
    check("K16.3 · öznesiz",role([poss,idea]) is None)
    check("K16.3 · ara sınır",role([gen,gap,poss,idea],2) is None)
    check("K16.3 · kişi uyuşmazlığı",role([("benim",key("ben","PRON","CASE_GEN")),poss,idea],1) is None)
    check("K16.3 · açık niteleme",run([gen,poss,det,noun],1)["supported"]==[a])
    check("K16.3 · yalnız ad",role([gen,("geleceği",n),noun],1) is None)
    relative = ("istediği",key("iste","VERB","PART_DIK","POSS_3_SING",end="ADJ"))
    check("K16.4 · iyelikli",role([relative,noun])=="K16.4")
    check("K16.4 · ortak ad",run([relative,conj,poss,noun])["anchor"]=="x/3")
    check("K16.4 · bağlaç sınırı",role([relative,conj,noun]) is None)
    check("K16.4 · AN",role([("gelen",key("gel","VERB","PART_AN",end="ADJ")),noun])=="K16.4")
    check("K16.4 · MIS",role([("bitmiş",key("bit","VERB","PART_MIS",end="ADJ")),noun])=="K16.4")
    check("K16.4 · AOR",role([("çalışır",key("çalış","VERB","PART_AOR",end="ADJ")),noun])=="K16.4")
    check("K16.4 · adlaşma",role([("geldiğini",key("gel","VERB","PART_DIK","POSS_3_SING","CASE_ACC",end="NOUN")),noun]) is None)
    check("K16.4 · başsız",role([relative,period]) is None)
    empty = ("renksiz",key("renk","NOUN","WITHOUT",end="ADJ"))
    stay = ("kaldı",key("kal","VERB","TAM_PAST","AGR_3_SING"))
    check("K15.1 · durum",run([empty,stay])["kind"]=="durum")
    check("K15.1 · ad",run([empty,det,noun])["anchor"]=="x/2")
    check("K15.1 · sıfat yetmez",role([adj,noun]) is None)
    check("K15.1 · tarz",role([("sessizce",key("ses","NOUN","WITHOUT","DERIV_MANNER_CA",end="ADV")),noun]) is None)
    check("K15.1 · ikileme",role([empty,empty,noun],1) is None)
    check("K15.1 · sınır",role([empty,noun],cut=1) is None)
    degree = ("çok",key("çok","ADV"))
    def retry(complete=True,known=False):
        s = seq([degree,adj,conj,degree,adj if known else ("bilinmeyen",),("idi",key("i","VERB","TAM_PAST","AGR_3_SING"))])
        s[4].update(word=True,complete=complete)
        v = inspect471(s,0,rules)
        return extend(s,0,v,rules)
    check("P471 · baş boş",retry().get("missing_head")=="x/4" and retry()["branch"] is None)
    check("P471 · aday üretme",not retry()["supported"] and retry()["kept"]==[degree[1]])
    check("P471 · eksik tarama",not retry(False).get("missing_head"))
    check("P471 · iki baş",retry(known=True)["branch"]=="K18.3")
    return passed
