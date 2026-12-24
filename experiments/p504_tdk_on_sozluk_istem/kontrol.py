"""Kullanıcı başlatıcısında çalışan küçük yapay kontroller."""
import json
from .hazirla import require,HERE,read
from .bag import fold,profile,finite,outer,possessive,inspect
from .sozluk import assess,evidence
from .olcum import score


def tests():
    checks=[]
    def check(name,ok):
        require(ok and name not in checks,name)
        checks.append(name)
    def k(stem,*tags,kind="NOUN",end=None):
        return json.dumps([stem,kind,[[x,"-"] for x in tags],end or kind],ensure_ascii=False)
    def verb(stem):
        return k(stem,"TAM_PAST","AGR_3_SING",kind="VERB")
    profiles={v["stem"]:profile(v) for v in read(HERE/"tdk.json")["verbs"]}
    check("Türkçe I",fold("IŞIK İŞ")=="ışık iş")
    check("Birleşik kod noktası",fold("I\u0307Z")=="iz")
    e=dict(query="göl",status="OK",url="yerel",headwords=[dict(headword="göl",id="1",tags=["isim"])])
    index=evidence([("örnek",[e,e,dict(query="saz",status="NO_RESULT",headwords=[],url="yerel"),
            dict(e,query="gol")])])
    check("Tam tür",assess(index,"GÖL","NOUN")["state"]=="tür destekli")
    check("Tekilleştirme",assess(index,"göl","NOUN")["ids"]=="1")
    check("Özel ad ayrımı",assess(index,"Göl","PROPN")["state"]=="tür farklı")
    check("Eksik tür",assess(index,"göl","ADJ")["state"]=="tür farklı")
    check("Etiket eşlemesi yok",assess(index,"göl","DUP")["state"]=="eşleme yok")
    check("Sorgulanmamış",assess(index,"taş","NOUN")["state"]=="sorgulanmadı")
    check("Sorgu sonuçsuz",assess(index,"saz","NOUN")["state"]=="sonuç yok")
    check("Yazım ayrımı",assess(index,"gol","NOUN")["state"]=="yazım farklı")
    check("Fiil profilleri",len(profiles)==15)
    check("Nesnesiz tek başına",profiles["kork"]["any"]==[])
    check("Nesnesizle birliktelik",profiles["yarış"]["any"]==["CASE_INS"] and profiles["yarış"]["nonobj"])
    check("Birden çok anlam",profiles["bak"]["any"]==["CASE_DAT"] and not profiles["bak"]["common"])
    check("Aynı anlamda iki istem",profiles["iste"]["common"]==["CASE_ACC"] and "CASE_ABL" in profiles["iste"]["any"])
    check("Eksik anlam",profiles["bekle"]["unmarked"]==6)
    check("Tek etiketli anlam",profiles["hoşlan"]["common"]==["CASE_ABL"])
    check("Yer istemi","CASE_LOC" in profiles["bulun"]["any"])
    check("Çekimli fiil",finite(verb("bekle"))=="bekle")
    check("Emir",finite(k("bak","TAM_IMP","AGR_2_SING",kind="VERB")) is None)
    check("Türemiş fiil",finite(k("bul","VOICE_PASS","TAM_PAST","AGR_3_SING",kind="VERB")) is None)
    check("Olumsuz fiil",finite(k("bak","POLARITY_NEG","TAM_PAST","AGR_3_SING",kind="VERB"))=="bak")
    check("Ortaç",finite(k("gel","PART_FUT",kind="VERB",end="ADJ")) is None)
    acc=k("çocuk","CASE_ACC")
    poss=k("çocuk","POSS_3_SING")
    dat=k("çocuk","CASE_DAT")
    both=k("çocuk","POSS_3_SING","CASE_ACC")
    left=[acc,poss]
    check("Dış belirtme",outer(both)=="CASE_ACC" and not possessive(both))
    check("İyelik yalın",outer(poss) is None and possessive(poss))
    check("İç hâl dışa taşmaz",outer(k("ev","CASE_LOC","REL_KI",end="ADJ")) is None)
    def pair(left,*right):
        return inspect(left,list(right),profiles)
    simple=pair(left,verb("bekle"))
    check("Belirtme ve iyelik",simple["acc_poss"] and simple["support"]["ortak"]==[0])
    check("Adaylar değişmedi",left==[acc,poss])
    check("Rakip ad",not pair(left,verb("bekle"),k("bekle"))["support"]["ortak"])
    check("İki ayrı fiil",not pair(left,verb("bekle"),verb("iste"))["unified"])
    check("Bilinmeyen fiil",pair(left,verb("gez")) is None)
    check("Çoklu aday korunur",pair([acc,both,poss],verb("bekle"))["support"]["genis"]==[0,1])
    check("Yönelme",pair([acc,dat],verb("bak"))["support"]["genis"]==[1])
    check("Nesnesiz zorlama yok",not pair(left,verb("kork"))["support"]["genis"])
    old=dict(status="multiple",gold_key=acc,selector="match",group=1)
    def metric(ix,paired=True,**kw):
        return score(dict(old,**kw),left,ix,True,paired)[0]
    check("Tek öneri",metric([0])["tracked"]==1)
    check("Eski doğru bozulur",metric([1])["net"]==-1)
    check("Eski yanlış düzelir",metric([0],selector="different")["net"]==1)
    check("Aday eksikliği",metric([0],status="pos_gap",selector="absent")["gap"]==1)
    check("İki uca farklı dayanak",metric([0],False)["joint"]==0)
    check("Çoklu destek",metric([0,1])["hit"]==1 and not metric([0,1])["tracked"])
    check("Boş küme",metric([])["active"]==0)
    check("Öğrenme grubunda kıyas yok",metric([1],group=0)["tracked"]==0)
    return checks
