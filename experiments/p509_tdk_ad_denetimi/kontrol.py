"""Kullanıcının başlattığı koşu için ağsız, yapay TDK ve yol sınamaları."""
import json
from experiments.p505_tdk_toplu_denetim.tdk import parse,url
from .bag import evidence,project,contrast,compact_path,key
from .sorgu import validate,checksum
from .hazirla import require
from .olcum import stats


def tests():
    passed=[]
    def check(name,condition):
        require(condition and name not in passed,name)
        passed.append(name)

    def refused(fn,*args):
        try:
            fn(*args)
        except (ValueError,KeyError,TypeError):
            return True
        return False

    word="güzellik"
    def item(head="güzellik",flag="0",tags=("isim",),ident="12"):
        return dict(madde=head,madde_id=ident,ozel_mi=flag,anlamlarListe=[
            dict(ozelliklerListe=[dict(tam_adi=t) for t in tags],anlam="örnek tanım")])

    def response(data):
        state,heads=parse(json.dumps(data,ensure_ascii=False).encode("utf8"))
        return dict(query=word,headwords=heads,status=state,url=url(word),utc="test",sha256="a"*64)

    def assess(*items):
        return evidence(word,response(list(items)))

    check("HTTPS kodlama",url(word)=="https://sozluk.gov.tr/gts?ara=g%C3%BCzellik")
    check("Çok sözcük yasak",refused(url,"iki kelime"))
    check("Sorgu işareti yasak",refused(url,"ad&ara=deneme"))
    check("Büyük harf yasak",refused(url,"Güzellik"))
    check("HTML geçersiz",refused(parse,b"<html>"))
    check("Boş yanıt belirsiz",refused(response,[]))
    check("Bilinmeyen hata sonuçsuz sayılmaz",refused(response,{"error":"hata"}))
    check("Geçersiz bayrak",refused(response,[item(flag="2")]))
    check("Geçersiz kimlik",refused(response,[item(ident="abc")]))
    ok=response([item()])
    validate([word],{word:ok})
    check("Tanım saklanmaz","anlam" not in str(ok["headwords"]))
    check("Başka madde kaydı",refused(validate,[word],{"farklılık":ok}))
    check("Eksik URL",refused(validate,[word],{word:dict(ok,url="")}))
    check("Önbellek özeti",checksum({"a":1,"b":2})==checksum({"b":2,"a":1})!=checksum({"a":1}))
    pending=evidence(word,None)
    check("Eksik kayıt isteği bekler",pending["pending"] and not pending["supported"])
    empty=evidence(word,response({"error":"Sonuç bulunamadı"}))
    check("Açık olumsuz yanıt",not empty["pending"] and empty["state"]=="sonuç yok")
    check("Madde başı tam",assess(item(head="güzellikler"))["state"]=="yazım farklı")
    check("Tür eksik",assess(item(tags=()))["state"]=="eşleme yok")
    check("Yalnız sıfat",assess(item(tags=("sıfat",)))["state"]=="tür farklı")
    check("Özel ad işareti",not assess(item(flag="1"))["supported"])
    check("Özel ad etiketi",not assess(item(tags=("özel isim","isim")))["supported"])
    check("Çakışan özel ad",not assess(item(),item(flag="1",ident="13"))["supported"])
    check("Farklı yazımın bayrağı taşınmaz",assess(item(),item(head="güzellikçi",flag="1"))["supported"])
    check("Belirsiz bayrak kaydı",assess(item(flag="?"))["flags"]==["?"])
    check("Yalnız adın kimliği",assess(item(tags=("sıfat",)),item(ident="20"))["ids"]==["20"])
    support=assess(item(head="GÜZELLİK"))
    check("Türkçe katlama",support["supported"])
    orig=key(["güzel","ADJ",[["A_NESS","NOUN"],["CASE_ACC","-"]],"NOUN"])
    goal=key([word,"NOUN",[["CASE_ACC","-"]],"NOUN"])
    t=compact_path(dict(original=orig,output="NOUN",lemma=word,analysis="a",mid="A_NESS",base="güzel",
                        suffix="liğ",record="s",partner="k",rest="i",cut=1))
    check("Kalan çekim korunur",t["candidate"]==goal)
    info=dict(word=word,keys=[orig],traces=[t,dict(t,analysis="b")])
    check("Ad uyuşmazlığı",refused(project,info,dict(support,word="delilik")))
    check("Kanıtsız sınır açılmaz",not project(info,pending) and not project(info,empty))
    edges=project(info,support)
    check("Aynı anahtarın iki fiziksel izi",len(edges)==1)
    hit=contrast(info,edges,goal,orig)
    check("Eksik hedefe ek görünüm",hit["only_new_hit"] and hit["chosen_hit"] and not hit["available"])
    guard=contrast(info,edges,orig,orig)
    check("Önceki doğru yol duruyor",guard["correct"] and guard["available"] and guard["choice_kept"])
    check("Doğrudan rakip",guard["from_choice"] and guard["rival_count"]==1 and guard["rewrite_risk"])
    check("Sabit anahtar listesi",info["keys"]==[orig])
    old=contrast(dict(info,keys=[orig,goal]),edges,orig,orig)
    check("Zaten var olan görünüm",old["existing_only"] and not old["rival"] and old["rewrite_risk"])
    alt=contrast(dict(info,keys=[orig,"alt"]),edges,"alt","alt")
    check("Başka yoldan rakip",alt["rival"] and not alt["from_choice"] and not alt["rewrite_risk"])
    check("Kayıtlı seçim kaybı",refused(contrast,info,edges,orig,"başka"))
    check("Yabancı dayanak",refused(contrast,info,{("yabancı",goal)},goal,orig))
    mixed=contrast(info,edges|{(orig,"diğer")},goal,None)
    check("Hedef ve rakip birlikte",mixed["mixed"] and not mixed["only_new_hit"])
    check("Kayıtsız seçimi sayma",not mixed["correct"] and not mixed["other_only"])
    check("Boş alt küme",stats([])["matched_words"]==stats([])["supported"]==0)
    return passed
