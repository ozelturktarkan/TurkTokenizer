"""Yalnız kullanıcı P447'yi başlattığında çalışan yapısal sınamalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require
from .bag import compare_all
from .izler import initial


def tests():
    rules=Rules()
    checks=[]
    def check(name,ok):
        require(ok,name)
        checks.append(name)
    def key(end,*tags):
        root="VERB" if end=="VERB" or any(t.startswith(("PART_","VN_")) for t in tags) else "NOUN"
        return json.dumps(["x",root,[[t,"-"] for t in tags],end],separators=(",",":"))
    def w(raw,*keys,state="word"):
        return dict(raw=raw,state=state,keys=list(keys))
    def probe(*words):
        units=[dict(u,address=f"s/{i}") for i,u in enumerate(words)]
        return next(t for t in compare_all(rules,units,initial(rules,units)) if t["index"]==0)
    def final(*words):
        return probe(*words)["modes"]["joint"]
    adv=key("ADV","DERIV_MANNER_CA")
    adj=key("ADJ","DERIV_SIMILAR_CA")
    ca=w("örnekçe",adv,adj)
    n=key("NOUN")
    dat=key("NOUN","CASE_DAT")
    imp=key("VERB","TAM_IMP","AGR_2_PLUR")
    opt=key("VERB","TAM_OPT","AGR_3_SING")
    strong=key("VERB","TAM_PAST","AGR_3_SING")
    first=w("ara",n,imp)
    oblique=w("öne",dat,opt)
    part=w("geldiği",key("ADJ","PART_DIK","POSS_3_SING"))
    pred=w("gitti",strong)
    gen=w("bunun",imp,key("PRON","CASE_GEN"))
    desc=w("yeni",key("ADJ"))
    obj=w("evini",key("NOUN","POSS_3_SING","CASE_ACC"))
    vn=key("NOUN","VN_MA","CASE_DAT")
    inf=w("görmeye",vn,opt)
    equ=w("yolca",key("NOUN","CASE_EQU"))
    mark=w(".",state="mark")
    check("Sonraki sıfat-fiil",final(ca,first,part)["linked"]=="s/2")
    check("Yönelme ve yüklem",final(ca,oblique,pred)["linked"]=="s/2")
    check("Zamir yönelmesi",final(ca,w("şuna",imp,key("PRON","CASE_DAT")),pred)["linked"]=="s/2")
    check("İlgi ve iyelikli nesne",final(ca,gen,desc,obj,pred)["linked"]=="s/4")
    check("Belirleyici şart değil",final(ca,gen,obj,pred)["linked"]=="s/3")
    check("Eksik iyelik",final(ca,gen,desc,w("evi",key("NOUN","CASE_ACC")),pred)["linked"]!="s/4")
    check("İki yoldan birleşik nesne kurma",final(ca,gen,w("nesne",key("NOUN","CASE_ACC"),
             key("NOUN","POSS_3_SING")),pred)["linked"]!="s/3")
    trace=probe(ca,oblique,inf,pred)
    check("İstek yerine eylem adı tanığı",trace["later"][0]["keys"]==[vn])
    check("Eylem adında dur",trace["modes"]["joint"]["linked"]=="s/2")
    check("Yüklem desteği ara",final(ca,oblique,inf,mark)["linked"]!="s/2")
    check("Yalın emir",final(ca,w("git",imp),mark)["linked"]=="s/1")
    check("Yalın istek",final(ca,w("gideyim",opt),mark)["linked"]=="s/1")
    check("Sondaki emir ve ad",final(ca,first,mark)["kind"]=="action")
    check("Sondaki istek ve ad",final(ca,oblique)["linked"]=="s/1")
    check("Yerleşik yüklemi atlama",final(ca,w("geldi",strong,dat,opt),pred)["linked"]!="s/2")
    check("Sonraki fiil tek başına yetmez",final(ca,w("git",imp),pred)["linked"]=="s/1")
    check("Denetimsiz sonraki fiil karşılaştırması",probe(ca,w("git",imp),pred)["modes"]["next"]["linked"]=="s/2")
    check("Emirden sonra noktalama",not probe(ca,first,mark,part)["later"])
    check("Bölünmüş birim sınırı",not probe(ca,first,w("...",state="stop"),part)["later"])
    check("Eksik aday sınırı",not probe(ca,oblique,w("ara"),pred)["later"])
    check("Bağlaç sınırı",not probe(ca,oblique,w("ve",key("CONJ")),pred)["later"])
    check("Yeni tarz sınırı",not probe(ca,oblique,ca,pred)["later"])
    check("Tek eşitlik başı ertelenir",final(ca,equ)["linked"] is None)
    check("Ertelemede tam aday kümesi",set(final(ca,equ)["kept"])=={adv,adj})
    check("Gerçek ad rakibi",final(ca,w("nesne",n,key("NOUN","CASE_EQU")))["kind"]=="noun")
    check("Eşitlik öncesi karşılaştırma",probe(ca,equ)["modes"]["rank"]["linked"]=="s/1")
    check("Zarf adayı yoksa üretme",final(w("örnekçe",adj),oblique,pred)["linked"]!="s/2")
    check("Önceki karar değişmedi",probe(ca,first,part)["modes"]["first"]["linked"]=="s/1")
    check("Ad ve zarf olasılıkları",set(final(ca,first,part)["kept"])=={adj,adv})
    check("Ayrı P416 adresi",rules.review(next(iter(rules.controls)),[adv],["ca_bicimi","eylemin_tarzi"])["status"]=="control_only")
    return checks
