"""Koşudaki yapısal kontroller. Örnek sayılarına katılmaz."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require
from .nitele import cues, scan_units


def tests():
    rules=Rules()
    passed=[]
    def check(name,ok):
        require(ok,name)
        passed.append(name)
    def key(pos,end,*tags):
        return json.dumps(["x",pos,[[s,"-"] for s in tags],end],separators=(",",":"))
    def word(raw,*keys,state="word"):
        return dict(raw=raw,state=state,keys=list(keys),address="SYN/0")
    def mark(s):
        return word(s,state="mark")
    def study(*units,index=0):
        return next(a for a in scan_units(rules,units) if a["index"]==index)
    n=word("nesne",key("NOUN","NOUN"))
    det=word("belirleyici",key("DET","DET"))
    ca=key("NOUN","ADJ","DERIV_SIMILAR_CA")
    adv=key("NOUN","ADV","DERIV_MANNER_CA")
    adj=word("örnekçe",ca,adv)
    fut=key("VERB","ADJ","PART_FUT")
    vn=key("VERB","NOUN","PART_FUT")
    verb=key("VERB","VERB","TAM_FUT","AGR_3_SING")
    mixed=word("yazacak",fut,vn,verb)
    num=word("245",state="number")
    magnitude=word("bin",key("NUM","NUM"))
    measure=word("liralık",key("NOUN","ADJ","FOR"))
    conj=word("bağlaç",key("CONJ","CONJ"))
    finite=word("yazdı",key("VERB","VERB","TAM_PAST","AGR_3_SING"))
    check("Sıradan ad",cues(n) is None)
    check("Yalnız yazım yetmez",cues(word("örnekçe",key("NOUN","NOUN"))) is None)
    check("Aday eksikliği",cues(word("örnekçe")) is None)
    check("K15.3",study(adj,n)["modes"]["joint"]["compatible"]==[ca])
    check("K16.2",study(mixed,n)["modes"]["joint"]["compatible"]==[fut])
    check("Tüm aday koşulu",not study(mixed,n)["modes"]["strict"]["branches"])
    check("Ortak tanık",study(word("yapacak",fut,vn),n)["modes"]["strict"]["compatible"]==[fut])
    check("Adlaşmış fiilden sıfat yaratma",not study(word("yapacak",verb,vn),n)["modes"]["joint"]["branches"])
    check("Çekimli fiili koru",verb in study(mixed)["modes"]["joint"]["kept"])
    check("Baş yoksa zarfı koru",adv in study(adj,finite)["modes"]["joint"]["kept"])
    check("Yalın ad ve eylem",study(adj,n,finite)["modes"]["joint"]["linked"] is None)
    check("Belirleyicili ad",study(adj,det,n,finite)["modes"]["joint"]["linked"]==2)
    check("Belirleyici atlanır",study(mixed,det,n)["modes"]["joint"]["linked"]==2)
    check("İlk ad yanılgısı",study(mixed,n,num,magnitude,measure,det,n)["modes"]["near"]["linked"]==1)
    check("Ölçü grubu",study(mixed,n,num,magnitude,measure,det,n)["modes"]["joint"]["linked"]==6)
    check("Genel sayı geçişi yok",study(mixed,num,n)["modes"]["joint"]["linked"] is None)
    check("Eşlenmiş parantez",study(mixed,mark("("),conj,mixed,mark(")"),det,n,index=3)["modes"]["joint"]["linked"]==6)
    check("Tek parantez engeli",study(mixed,mark(")"),det,n)["modes"]["joint"]["linked"] is None)
    check("Noktalama sınırı",study(mixed,mark(","),n)["modes"]["joint"]["linked"] is None)
    check("Bilinmeyen ara sözcük",study(mixed,word("ara"),n)["modes"]["joint"]["linked"] is None)
    check("Başlık sınırı",study(word("ÖZNE"),word("YAZACAK",fut,verb),word("Yeni",key("NOUN","NOUN")),
          index=1)["modes"]["joint"]["linked"] is None)
    check("Korumalı kayıt",study(mixed,word("özel",state="stop"),n)["modes"]["joint"]["linked"] is None)
    check("Soru",study(mixed,word("mi",key("PART","VERB","COP_PRESENT","AGR_3_SING")),mark("?"))["location"]["guards"]==["question"])
    check("Ayrı kontrol adresi",rules.review(next(iter(rules.controls)),[ca],["ca_bicimi","nitelik_ada_bagli"])["status"]=="control_only")
    return passed
