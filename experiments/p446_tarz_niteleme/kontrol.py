"""Yalnız kullanıcı koşusunda çalışacak sentetik sınamalar."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import json, require
from .bag import local, with_context


def tests():
    checks=[]
    rules=Rules()
    def check(label,ok):
        require(ok,label)
        checks.append(label)
    def key(end,*tags):
        return json.dumps(["x","NOUN",[[k,"-"] for k in tags],end],separators=(",",":"))
    def w(raw,*keys,state="word"):
        return dict(raw=raw,keys=list(keys),state=state)
    def m(raw):
        return w(raw,state="mark")
    def seq(*tokens,sid="a"):
        return [dict(t,address=f"{sid}/{k}") for k,t in enumerate(tokens)]
    def result(*tokens,i=0,mode="joint"):
        return next(t for t in local(rules,seq(*tokens)) if t["index"]==i)["modes"][mode]
    adv=key("ADV","DERIV_MANNER_CA")
    adj=key("ADJ","DERIV_SIMILAR_CA")
    equ=key("NOUN","CASE_EQU")
    ca=w("örnekçe",adv,adj,equ)
    without=w("örneksizce",key("ADV","WITHOUT","DERIV_MANNER_CA"),adj)
    n=w("nesne",key("NOUN"))
    det=w("bir",key("DET"))
    v=w("gitti",key("VERB","TAM_PAST","AGR_3_SING"))
    cv=w("gelip",key("ADV","CONV_IP"),key("NOUN"))
    part=w("gelen",key("ADJ","PART_AN"))
    dup=w("hızlı",key("ADJ"))
    stop=w("...",state="stop")
    check("Biçim tek başına yetmez",not local(rules,seq(w("örnekçe",key("NOUN")),v)))
    check("Eksik adaydan bağ yok",not local(rules,seq(w("örnekçe"),n)))
    check("Tarz",result(ca,v)["compatible"]==[adv])
    check("Ad niteliği",result(ca,n)["compatible"]==[adj])
    check("Basit eşitlik yolu korunur",equ in result(ca,n)["kept"])
    check("Ad koşulu ayrı",result(ca,n,mode="noun")["kept"]==[adj])
    check("Eylem koşulu ayrı",result(ca,n,v,mode="action")["linked"]=="a/2")
    check("Belirleyicili ad",result(ca,det,n,v)["linked"]=="a/2")
    check("Yalın ad ve çekimli fiil",result(ca,n,v)["linked"]=="a/2")
    check("İkincil sıfat korunur",adj in result(ca,n,v)["kept"])
    check("Yalın ad ve sıfat-fiil",adv in result(ca,n,part)["kept"])
    check("Zarf-fiil ve ad rakibi",result(ca,cv,v)["kind"]=="action")
    check("Yoksunluk ve yer tamlayıcısı",result(without,w("evde",key("NOUN","CASE_LOC")),part)["linked"]=="a/2")
    check("Yüklenen nitelik olasılığı",result(ca,w("bulduğu",key("ADJ","PART_DIK")))["linked"] is None)
    check("Eylem sonrası",result(v,ca,i=1)["linked"]=="a/0")
    check("Aynı cümlede ikileme",result(ca,m(","),dup,dup,v)["linked"]=="a/4")
    check("Kapalı alıntı",result(ca,m(","),m('"'),v,m('"'),v)["linked"]=="a/5")
    check("Açık alıntıyı geçme",result(ca,m(","),m('"'),v)["linked"] is None)
    check("Bölünmüş birim",result(ca,stop,v)["linked"] is None)
    check("Bilinmeyeni aşma",result(ca,w("ara"),v)["linked"] is None)
    check("Bağlaç sınırı",result(ca,w("ve",key("CONJ")),v)["linked"] is None)
    check("Dayanak yoksa bütün yollar",set(result(ca)["kept"])=={adj,adv,equ})
    check("Olmayan zarfı üretme",result(w("örnekçe",adj),v)["linked"] is None)
    group=local(rules,seq(ca,m(","),ca,n,v))
    check("İki ortak baş",len(group)==2 and all(t["modes"]["joint"]["linked"]=="a/4" for t in group))
    def context(*history,tail=stop):
        u=seq(ca,tail,sid="b")
        return with_context(rules,u,local(rules,u),history)[0]["modes"]
    check("Önceki ortak eylem",context(group)["context"]["linked"]=="a/4")
    check("Yerel sonuç değişmez",context(group)["joint"]["linked"] is None)
    check("Tek öncül yetmez",context(group[:1])["context"]["linked"] is None)
    check("Birden çok öncül",context(group,local(rules,seq(ca,m(","),ca,n,v,sid="c")))["context"]["linked"] is None)
    check("Kapanmamış söz",context(group,tail=m(","))["context"]["linked"] is None)
    check("Kontrol adresi",rules.review(next(iter(rules.controls)),[adv],["ca_bicimi","eylemin_tarzi"])["status"]=="control_only")
    return checks
