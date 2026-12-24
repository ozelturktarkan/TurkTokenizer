"""Karşı örnekler ve maskeleme denetimleri yalnız kullanıcı koşusunda çalışır."""
import json
from .bag import evaluate
from .ek import exclusion,norm
from .bag import ARRIVE,EXIST,split
from .hazirla import require


def tests():
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def key(r,p,*ts,end=None):
        return json.dumps([r,p,[[t,"-"]for t in ts],end or p],ensure_ascii=False)
    def w(raw,*keys,group=0,complete=True):
        return dict(raw=raw,keys=list(keys),word=bool(keys),complete=complete,group=group)
    def group(seq,mode="full"):
        return evaluate(seq,len(seq)-1)[mode]
    def pick(seq,mode="full"):
        return group(seq,mode)["paths"]

    verb=key("var","VERB","TAM_PAST","AGR_3_SING")
    cop=key("var","NOUN","COP_PAST","AGR_3_SING",end="VERB")
    adj=key("var","ADJ","COP_PAST","AGR_3_SING",end="VERB")
    past=w("vardı",verb,cop,adj)
    vc=key("var","VERB","TAM_COND","AGR_3_SING")
    cc=key("var","ADJ","COP_COND","AGR_3_SING",end="VERB")
    cond=w("varsa",vc,cc)
    report=key("var","VERB","TAM_EVID","COP_PAST","AGR_3_SING")
    other=key("var","VERB","PART_MIS","COP_PAST","AGR_3_SING")
    evid=w("varmıştı",report,other)
    one=w("bir",key("bir","DET"))
    state=w("hali",key("hal","NOUN","CASE_ACC"),key("hal","NOUN","POSS_3_SING"))
    person=w("adamın",key("adam","NOUN","CASE_GEN"))
    letter=w("mektup",key("mektup","NOUN"))
    letters=w("mektuplar",key("mektup","NOUN","NUMBER_PL"))
    bag=w("çantada",key("çanta","NOUN","CASE_LOC"))
    home=w("eve",key("ev","NOUN","CASE_DAT"))
    when=w("çoktan",key("çoktan","ADV"))
    title=w("yeni",key("yeni","ADJ"))
    seen=w("yazılmış",key("yaz","VERB","VOICE_PASS","PART_MIS",end="ADJ"))
    source=w("Ankara’dan",key("Ankara","PROPN","CASE_ABL"))
    gap=dict(source,keys=[])
    nobody=w("ne",key("ne","PRON"))
    scene=[bag,gap,seen,letters,past]
    check("Ad ve sıfat korunur",pick([one,state,past])==[cop,adj])
    check("Yalın ad",pick([one,letter,past])==[cop,adj])
    check("Ad ve sıfat nitelemesi",pick([one,title,letter,past])==[cop,adj])
    check("Yakındaki iki sözcük yetmez",not pick([one,title,letter,past],"near"))
    check("Ad öbeği",pick([one,letter,state,cond])==[cc])
    check("İlgi ve iyelik",group([person,state,past])["kind"]==EXIST)
    check("İyelik yok",not pick([person,letter,past]))
    check("Bulunma ve ad",pick([bag,letters,past])==[cop,adj])
    check("Soru sözcüğü",pick([bag,nobody,cond])==[cc])
    check("Soru yalnız",not pick([nobody,cond]))
    check("Ayrılma adaylı",pick([bag,source,seen,letters,past],"strict")==[cop,adj])
    check("Ayrılma adaysız",not pick(scene,"strict"))
    check("Yazım ipucu",pick(scene)==[cop,adj])
    check("Yazım ipucu bayrağı",evaluate(scene,4)["extended"])
    check("Düz kesme",pick([bag,dict(gap,raw="Van'dan"),seen,letters,cond])==[cc])
    check("Geçersiz ek",not pick([bag,dict(gap,raw="Van'da"),seen,letters,past]))
    check("Yarım tarama",not pick([bag,dict(gap,complete=False),seen,letters,past]))
    check("Eksik edilgen",not pick([bag,gap,title,letters,past]))
    check("Bölünmüş grup",not pick([dict(bag,group=5),gap,seen,letters,past]))
    check("Bulunma zorunlu",not pick([home,gap,seen,letters,past]))
    check("Harekete yazım kanıtı yok",not pick([bag,gap,seen,letters,evid]))
    check("Adaysız kaynak ve nokta",not pick([bag,w("."),seen,letters,past]))
    check("Yönelme ve geçmiş",pick([home,past])==[verb])
    check("Yönelme ve koşul",pick([home,cond])==[vc])
    check("Öğrenilmiş geçmiş",pick([home,evid])==[report])
    check("Zaman aralığı",group([home,when,past])["kind"]==ARRIVE)
    check("İki zaman sözcüğü",not pick([home,when,when,past]))
    check("Arada ad",not pick([home,letter,past]))
    check("Tek başına çoğul",not pick([letters,past]))
    check("Belirtme kanıt sayılmaz",not pick([state,past]))
    check("Tek başına yüklem",not pick([past]))
    check("Bağlaç sınırı",not pick([one,w("ve",key("ve","CONJ")),state,past]))
    check("Hedef yarım",not pick([home,dict(past,complete=False)]))
    check("Ayrı grup",not pick([home,dict(past,group=1)]))
    check("Adaysız hedef",not pick([home,w("vardı")]))
    check("Eylem yok",not pick([home,w("vardı",cop)]))
    check("Ad yolu yok",not pick([one,letter,w("vardı",verb)]))
    check("Çatışan yönelme",not pick([one,w("eve",*home["keys"],*letter["keys"]),past]))
    check("Başka kök",split([key("kal","VERB","TAM_PAST","AGR_3_SING")])==([],[]))
    check("Çoğul kişi dışarıda",split([key("var","VERB","TAM_PAST","AGR_3_PLUR")])==([],[]))
    check("Öteki biçim",evaluate([home,dict(past,raw="vardır")],1) is None)
    check("Türkçe büyük harf",pick([home,dict(past,raw="VARDI")])==[verb])
    check("Yazım eşleme",norm(["VARSA","VARDI"])==("varsa","vardı"))
    check("Aynı belge",exclusion("a",("b",),{"a"},set(),set())=="belge")
    check("Aynı metin",exclusion("a",("b",),set(),{("b",)},set())=="metin")
    check("Tekrarlanan kayıt",exclusion("a",("b",),set(),set(),{("b",)})=="tekrar")
    check("Ek kayıt",exclusion("a",("b",),set(),set(),set()) is None)
    return passed
