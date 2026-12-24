"""Yalnız kullanıcı başlattığında, ağsız yapay sınamalar."""
from .bag import compact,comparison,context,fold,nominal,variants
from .hazirla import require
from .tdk import parse,assess,url
from .olcum import review


def tests():
    passed=[]
    def check(label,ok):
        require(label not in passed and ok,label)
        passed.append(label)
    def rejects(fn):
        try:
            fn()
        except (ValueError,KeyError,TypeError,AttributeError):
            return True
        return False
    def answer(query,heads):
        return dict(query=query,headwords=heads,status="OK" if heads else "NO_RESULT")
    def mock(word,tag="isim",flag="0"):
        return answer(word,[dict(id="1",headword=word,tags=[tag],ozel_mi=flag)])
    def raw(obj):
        return compact(obj).encode("utf8")
    r=mock("kedi")
    def paths(word):
        return nominal(word,[r])
    check("Türkçe küçük harf",fold("Iİ")=="ıi")
    check("Birleşik Unicode",fold("I\u0307")=="i")
    check("Yalın",paths("Kedi")==[["kedi","NOUN",[],"NOUN"]])
    check("Çoğul",paths("kediler")[0][2]==[["NUMBER_PL","-"]])
    check("Bulunma",paths("kedide")[0][2]==[["CASE_LOC","-"]])
    check("Yönelme",paths("kediye")[0][2]==[["CASE_DAT","-"]])
    check("İyelik",paths("kedisi")[0][2]==[["POSS_3_SING","-"]])
    check("Belirtme",paths("kediyi")[0][2]==[["CASE_ACC","-"]])
    check("Çoğul ve iyelik rakipleri",len(paths("kedileri"))==3)
    check("Nesne olasılığı",any(v[2]==[["NUMBER_PL","-"],["CASE_ACC","-"]] for v in paths("kedileri")))
    check("Ek fiil",paths("KEDİYDİ")[0][2:]==[[["COP_PAST","VERB"],["AGR_3_SING","-"]],"VERB"])
    check("Kesme silinmez",not paths("Kedi'ye"))
    check("Aksan silinmez",not paths("kédiler"))
    check("Kapsam dışı ek",not paths("kediden"))
    check("Tür engeli",not nominal("kedi",[mock("kedi","sıfat")]))
    check("Kalın ünlü",not nominal("kapıler",[mock("kapı")]))
    check("Kesme denemesi",variants("kedide",[r])["kesme"]=="Kedi'de")
    check("Yalın kesmesiz","kesme" not in variants("kedi",[r]))
    check("Türkçe büyük harf",variants("kedi",[r])["büyük"]=="KEDİ")
    check("Baş harf",variants("inci",[])["baş harf"]=="İnci")
    check("Yüzey korunur",variants("Kédİ",[r])["ham"]=="Kédİ")
    check("Sağ kesme",context(["İzmir’de"],0)["apostrophe"])
    check("Cümle başı",context(["Bir","gün"],0)["initial"] and not context(["Bir","gün"],1)["initial"])
    key=compact(paths("kedi")[0])
    prop=compact(["kedi","PROPN",[],"PROPN"])
    check("Aynı tür",comparison([key],key)["exact"])
    check("Ayrı özel ad",comparison([prop],key)["has_proper"] and not comparison([prop],key)["exact"])
    check("Farklı son tür",not comparison([prop],key)["same_suffix"])
    check("Boş aday",not comparison([],key)["same_root"])
    check("Sorgu kodlaması",url("ölçü").endswith("%C3%B6l%C3%A7%C3%BC"))
    check("Sözcük sınırı",rejects(lambda:url("iki kelime")))
    check("Adres sınırı",rejects(lambda:url("x&y")))
    check("Sayılı biçim",url("4x4").endswith("=4x4"))
    sense=dict(ozelliklerListe=[dict(tam_adi="isim")],anlam="örnek")
    item=dict(madde="Kedi",madde_id=4,ozel_mi="0",anlamlarListe=[sense,{}])
    status,heads=parse(raw([item]))
    check("Madde ve kimlik",status=="OK" and heads==[dict(id="4",headword="Kedi",tags=["isim"],ozel_mi="0")])
    check("Açık sonuçsuz",parse(raw({"error":"Sonuç bulunamadı"}))==("NO_RESULT",[]))
    check("Ağ yanıtı",rejects(lambda:parse(b"<html>")))
    check("Boş dizi",rejects(lambda:parse(b"[]")))
    check("Bilinmeyen hata",rejects(lambda:parse(raw({"error":"limit"}))))
    check("Eksik anlamlar",rejects(lambda:parse(raw([dict(item,anlamlarListe=[])]))))
    check("Bekleyen",assess("kedi","NOUN",None)["state"]=="bekliyor")
    check("Sonuçsuz",assess("kedi","NOUN",answer("kedi",[]))["state"]=="sonuç yok")
    check("Yazım farkı",assess("kedi","NOUN",answer("kedi",mock("kédi")["headwords"]))["state"]=="yazım farklı")
    check("Tam madde",assess("kedi","NOUN",answer("kedi",heads))["state"]=="tür destekli")
    check("Tür farkı",assess("kedi","ADJ",r)["state"]=="tür farklı")
    check("Tür eşlemesi",assess("kedi","DUP",r)["state"]=="eşleme yok")
    special=assess("kedi","PROPN",mock("kedi",flag="1"))
    check("Özel alan ayrı",special["special_review"] and special["state"]=="tür farklı")
    check("Açık özel tür",assess("kedi","PROPN",mock("kedi","özel isim"))["state"]=="tür destekli")
    check("Başka sorgu",rejects(lambda:assess("kediler","NOUN",r)))
    check("Özel ad grubu",review(dict(pos="PROPN"),special)=="özel ad kaynağı")
    check("Özel işareti",review(dict(pos="NOUN"),special)=="özel ad ve tür")
    check("Rakip tür grubu",review(dict(pos="NOUN",lexicon="other_pos"),assess("kedi","NOUN",r))=="rakip tür")
    return passed
