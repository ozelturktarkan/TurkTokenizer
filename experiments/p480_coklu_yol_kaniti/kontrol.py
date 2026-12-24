"""Yapay çiftler yalnız kullanıcı koşusunda değerlendirilir."""
import json
from .hazirla import require
from .bag import evaluate


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*steps,end=None):
        return json.dumps([root,pos,[[s,"-"] if isinstance(s,str) else list(s) for s in steps],end or pos],
                          ensure_ascii=False)
    def word(*keys,raw="örnek",group=0,complete=True):
        return dict(raw=raw,keys=list(keys),group=group,complete=complete,word=bool(keys))
    def run(keys,left=(),right=(),branch="K16.3",complete=True):
        seq = list(left)+[word(*keys,complete=complete)]+list(right)
        return evaluate(seq,len(left),branch,keys)
    def result(*args,**kw):
        return run(*args,**kw)["full"]
    a = key("izle","VERB",("PART_AN","ADJ"),end="ADJ")
    b = key("iz","NOUN",("MAKE","VERB"),("PART_AN","ADJ"),end="ADJ")
    c = key("iz","NOUN",("MAKE","VERB"),("PART_AN","NOUN"),end="NOUN")
    base = [a,b]
    v = run(base)
    check("Aynı fiil dizisi",v["shape"]==v["full"]==[a])
    check("Girdi korunur",base==[a,b] and v["old"]==base and not v["applied"])
    check("Aday sırası",result([b,a])==[a])
    check("Son tür farklı",result([a,c])==[a,c])
    check("Tek destek",result([b])==[b])
    check("Boş destek",result([])==[])
    check("Eksik tarama",result(base,complete=False)==base)
    check("Görev yok",result(base,branch=None)==base)
    other = key("bekle","VERB",("PART_AN","ADJ"),end="ADJ")
    check("Başka gövde",result([b,other])==[b,other])
    pass1 = key("bul","VERB",("VOICE_PASS","VERB"),("CONV_MADAN","ADV"),end="ADV")
    pass2 = key("bulun","VERB",("CONV_MADAN","ADV"),end="ADV")
    check("Edilgen korunur",result([pass1,pass2])==[pass1,pass2])
    caus1 = key("kapa","VERB",("VOICE_CAUS","VERB"),("VN_MA","NOUN"),end="NOUN")
    caus2 = key("kapat","VERB",("VN_MA","NOUN"),end="NOUN")
    check("Ettirgen korunur",result([caus1,caus2])==[caus1,caus2])
    direct = key("yaz","VERB",("PART_FUT","NOUN"),"POSS_3_SING",end="NOUN")
    via = key("yaz","VERB",("PART_FUT","ADJ"),("ZERO_NOUN","NOUN"),"POSS_3_SING",end="NOUN")
    wrong = key("yaz","VERB",("PART_FUT","ADJ"),("ZERO_NOUN","NOUN"),"POSS_2_SING",end="NOUN")
    check("İyelikli adlaşma",result([via,direct])==[direct])
    check("Farklı iyelik",result([wrong,direct])==[wrong,direct])
    p = key("yaş","NOUN","POSS_2_SING","CASE_LOC")
    q = key("yaş","NOUN","POSS_3_SING","CASE_LOC")
    r = key("yaş","ADJ",("ZERO_NOUN","NOUN"),"POSS_2_SING","CASE_LOC",end="NOUN")
    noun = word(key("kitap","NOUN"))
    num = word(key("beş","NUM"))
    gen = word(key("iş","NOUN","CASE_GEN"))
    pron = word(key("sen","PRON","CASE_GEN"),key("se","NOUN","CASE_GEN"))
    x = run([p,q,r],[num],branch="K09.2")
    check("Ad ve sayı ayrı",x["shape"]==[p,q] and x["full"]==[q])
    check("Sayı ve zaman",result([p,q],[num],branch="K12.2")==[q])
    check("İlgi hâli",result([p,q],[gen],branch="K09.2")==[q])
    check("Zamir belirsizliği",result([p,q],[pron],branch="K09.2")==[p,q])
    check("İlgi yok",result([p,q],[noun],branch="K09.2")==[p,q])
    check("Grup sınırı",result([p,q],[dict(gen,group=1)],branch="K09.2")==[p,q])
    check("Eksik tamlayan",result([p,q],[dict(gen,complete=False)],branch="K09.2")==[p,q])
    check("Başka dalda kişi sabit",result([p,q],[gen])==[p,q])
    attr = key("gör","VERB",("PART_DIK","ADJ"),"POSS_2_SING",end="ADJ")
    nom = key("gör","VERB",("PART_DIK","NOUN"),"POSS_2_SING",end="NOUN")
    check("Niteleme",result([attr,nom],right=[noun],branch="K05.5")==[attr])
    check("Yalın baş yok",result([attr,nom],right=[gen],branch="K05.5")==[attr,nom])
    obj = word(key("metin","NOUN","CASE_ACC"))
    dat = word(key("hesap","NOUN","CASE_DAT"))
    clitic = word(key("da","CONJ"),raw="da")
    imp = key("kat","VERB","TAM_IMP","AGR_2_PLUR")
    pas = key("kat","VERB","VOICE_PASS","TAM_IMP","AGR_2_SING")
    check("Etkin emir",result([pas,imp],[obj,dat],branch="K10.2")==[imp])
    check("Arada bağlaç",result([imp,pas],[obj,clitic,dat],branch="K10.2")==[imp])
    check("Nesnesiz emir",result([imp,pas],[dat],branch="K10.2")==[imp,pas])
    check("Yönelme yok",result([imp,pas],[obj],branch="K10.2")==[imp,pas])
    finite = key("al","VERB","TAM_EVID","COP_PAST","AGR_3_SING")
    part = key("al","VERB","PART_MIS","COP_PAST","AGR_3_SING")
    check("Sonda nesne",result([finite,part],[dat],[obj],"K10.2")==[finite])
    check("Çekim belirsiz",result([finite,part],[dat],branch="K10.2")==[finite,part])
    check("Başka görev",result([finite,part],[dat],[obj],"K16.4")==[finite,part])
    action = key("al","VERB",("VN_MA","NOUN"),end="NOUN")
    neg = key("al","VERB","POLARITY_NEG","TAM_IMP","AGR_2_SING")
    check("Eylem adı ve olumsuz emir",result([neg,action],[obj,dat],branch="K10.2")==[neg,action])
    check("Bağlam yokken sıralama sabit",result([q,p])==[q,p])
    try:
        evaluate([word(a)],0,"K16.4",[b])
    except ValueError:
        guarded = True
    else:
        guarded = False
    check("Yabancı yol",guarded)
    return passed
