"""Yalnız kullanıcı koşusunda. Sınırlar ve önceki kararlar için küçük karşılaştırmalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import evaluate
from .hazirla import require


def tests():
    rules,passed = Rules(),[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def seq(words,sid="z.1",cut=None):
        return [dict(address=f"{sid}/{i}",raw=w,word=bool(keys),keys=keys,complete=bool(keys),
                     group=int(cut is not None and i>=cut)) for i,(w,*keys) in enumerate(words)]
    noun = ("soru",key("soru","NOUN"))
    obj = ("soruyu",key("soru","NOUN","CASE_ACC"))
    adj = ("açık",key("açık","ADJ"))
    adv = key("sor","VERB","CONV_MADAN",end="ADV")
    vn = key("sor","VERB","VN_MA","CASE_ABL",end="NOUN")
    ask = ("sormadan",vn,adv)
    comma,dot = (",",),(".",)
    past = ("gitti",key("git","VERB","TAM_PAST","AGR_3_SING"))
    aux = ("ediyor",key("et","VERB","TAM_PROG1","AGR_3_SING"))
    prep = ("için",key("iç","VERB","TAM_IMP","AGR_2_PLUR"),key("için","ADP"))
    cop = ("okuldaymış",key("okul","NOUN","CASE_LOC","COP_EVID","AGR_3_SING",end="VERB"))
    like = ("gibi",key("gibi","ADP"))
    lead = [obj,ask,comma,noun,comma]
    phrase = lead+[noun,prep,cop,like,noun,aux,dot]
    def trial(words,cut=None,branch=None):
        units = seq(words,cut=cut)
        v = units[1]
        old = dict(position=v["address"],raw=v["raw"],kept=v["keys"],branch=branch,
                   reason="önce",anchor=None,anchor_keys=[],supported=[],event=None,applied=False)
        return evaluate(units,1,old,rules)
    def link(*args,**kw):
        return trial(*args,**kw)[1]["anchor"]
    a,b = trial(phrase)
    check("Yalın taramada iki rakip",a["anchor"] is None)
    check("Öbeklerle uzak bağ",b["anchor"]=="z.1/10" and b["event"]==b["anchor"])
    check("İki rakip izi",len(b["skipped"])==2 and b["commas"]==2 and b["distance"]==9)
    check("Yalnız zarf-fiil",b["supported"]==[adv] and b["kept"]==[vn,adv] and not b["applied"])
    check("Yüklem adayları",b["anchor_keys"]==b["event_keys"]==[aux[1]])
    check("Yalın nesne",link([noun]+phrase[1:])=="z.1/10")
    check("Belirtmeli nesne",link(lead+[past,dot])=="z.1/5")
    check("Öbek gereksiz",trial(lead+[past])[0]==trial(lead+[past])[1])
    check("Tek virgül yakın",link([obj,ask,comma,noun,past]) is None)
    check("Tek virgül uzak",link([obj,ask,comma]+[noun]*12+[past])=="z.1/15")
    check("Pencere sonu",link([obj,ask,comma]+[noun]*46+[past])=="z.1/49")
    check("Pencere dışı",link([obj,ask,comma]+[noun]*47+[past]) is None)
    check("İlgeç",link(lead+[noun,prep,noun,past])=="z.1/8")
    check("İlgeç adayı yok",link(lead+[noun,prep[:2],noun,past]) is None)
    check("İlgeç öncesi ad yok",link(lead+[adj,prep,noun,past]) is None)
    check("Ek-fiil ve gibi",link(lead+[cop,like,past])=="z.1/7")
    check("Benzetme yok",link(lead+[cop,noun,past]) is None)
    check("İlgeçsiz gibi",link(lead+[cop,("gibi",key("gibi","NOUN")),past]) is None)
    check("İlk yüklem aşılmaz",link(lead+[past,comma,past]) is None)
    check("Emir yok",link(lead+[prep]) is None)
    check("Olumsuzluk",link(lead+[("gitmedi",key("git","VERB","POLARITY_NEG","TAM_PAST","AGR_3_SING"))]) is None)
    check("Eksik yardımcı çerçevesi",link(lead+[adj,aux]) is None)
    check("Zaman ilgeci",link(lead+[("önce",key("önce","ADP")),past]) is None)
    check("İkinci zarf-fiil",link(lead+[ask,past]) is None)
    check("Önceki K13.5",trial(phrase,branch="K13.5")[1]["branch"]=="K13.5")
    check("Önceki K13.1",trial(phrase,branch="K13.1")[1]["branch"]=="K13.1")
    check("Hedef ad yolu",link([obj,("sormadan",vn)]+phrase[2:]) is None)
    check("Nesne eksik",link([adj]+phrase[1:]) is None)
    check("Virgül yok",link([obj,ask]+phrase[3:]) is None)
    check("Çift virgül",link(lead+[comma,past]) is None)
    check("Grup sınırı",link(phrase,cut=6) is None)
    check("Sol grup sınırı",link(phrase,cut=1) is None)
    check("Alıntı",link(lead+[('"',),past]) is None)
    check("Kesin sınır",link(lead+[dot,past]) is None)
    check("Bağlaç",link(lead+[("ama",key("ama","CONJ")),past]) is None)
    check("Bilinmeyen ara birim",link(lead+[("xxx",),past]) is None)
    check("Yüklemsiz",link(lead+[noun,dot]) is None)
    return passed
