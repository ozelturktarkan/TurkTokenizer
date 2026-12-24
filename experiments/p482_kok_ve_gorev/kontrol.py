"""Yapay sınamalar kullanıcı koşusunda çalıştırılır."""
import json
from .hazirla import require
from .bag import evaluate, order_pair, nominal_root
from .tanik import cues, outside


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def word(raw,*keys,group=0,complete=True):
        return dict(raw=raw,keys=list(keys),word=True,group=group,complete=complete)
    def run(words,i,branch,proof=None,risk=None,old=None):
        opts = words[i]["keys"] if old is None else old
        return evaluate(words,i,branch,opts,proof or {},risk)
    names = {"NOUN":["a","b"],"ADJ":[]}
    specs = {"NOUN":[],"ADJ":["a","b"]}
    n = key("genç","NOUN","COP_WHILE",end="ADV")
    a = key("genç","ADJ","COP_WHILE",end="ADV")
    young = word("gençken",n,a)
    def root(proof,u=young):
        return run([u],0,"K12.2",proof)
    check("Ad kanıtı",root(names)["full"]==[n])
    check("Sıfat kanıtı",root(specs)["full"]==[a])
    check("Yerel aşamada kanıt yok",root(names)["shape"]==[n,a])
    check("Tek tanık",root({"ADJ":["a"]})["full"]==[n,a])
    check("Yinelenen tanık",root({"ADJ":["a","a"]})["full"]==[n,a])
    check("Çatışma",root(dict(names,ADJ=["c"]))["full"]==[n,a])
    check("Eksik arama",root(names,dict(young,complete=False))["full"]==[n,a])
    check("Tek yolu koru",root(specs,word("gençken",n))["full"]==[n])
    check("Ayrı kökler",not nominal_root("K12.2",[n,key("iyi","ADJ","COP_WHILE",end="ADV")]))
    me = word("Ben",key("ben","PRON"))
    noun = key("usta","NOUN","COP_PRESENT","AGR_1_SING",end="VERB")
    adj = key("usta","ADJ","COP_PRESENT","AGR_1_SING",end="VERB")
    dat = key("us","NOUN","CASE_DAT","COP_PRESENT","AGR_1_SING",end="VERB")
    master = word("ustayım",noun,adj,dat)
    check("Özne ve yönelme",run([me,master],1,"K09.2",names)["full"]==[noun,dat])
    check("Özne yok",run([master],0,"K09.2",names)["full"]==master["keys"])
    check("Özne sınırı",run([dict(me,group=2),master],1,"K09.2",names)["full"]==master["keys"])
    check("Derece",cues(("daha","genç"),[],{"genç"})=={("genç","ADJ")})
    check("Bir öncesi",cues(("genç","bir"),[],{"genç"})=={("genç","ADJ")})
    edge = dict(ek="hypothesis",gen=["ofis"],heads=["usta"])
    check("Ad başı",cues((),[edge],{"usta"})=={("usta","NOUN")})
    check("Karışık baş",not cues((),[dict(edge,heads=["usta","iş"])],{"usta"}))
    check("Engellenen bağ",not cues((),[dict(edge,ek="blocked")],{"usta"}))
    rows = [("ADJ",d,s,(t,)) for d,s,t in (("a","1","x"),("b","2","y"),("c","3","z"),
              ("d","4","z"),("c","5","w"),("e","6","v"))]
    check("Aynı belge ve aynı cümle dışarıda",outside(rows,"a",("y",))["ADJ"]==["3","6"])
    part = key("yaz","VERB","VOICE_PASS","PART_MIS",end="ADJ")
    lex = key("yazıl","VERB","PART_MIS",end="ADJ")
    written = word("yazılmış",part,lex)
    book = word("kitap",key("kitap","NOUN"))
    source = word("İl'den")
    def passive(x=source,y=written,z=book):
        return run([x,y,z],1,"K16.4")["full"]
    check("Kesme ve ayrılma",passive()==[part])
    check("Adaylı ayrılma",passive(word("evden",key("ev","NOUN","CASE_ABL")))==[part])
    check("Farklı hâl",passive(word("İl’de"))==[part,lex])
    check("Eksik sorgu",passive(dict(source,complete=False))==[part,lex])
    check("Boşluk sınırı",passive(dict(source,group=1))==[part,lex])
    check("Ad yok",passive(z=me)==[part,lex])
    check("Başka gövde",len(passive(y=word("x",part,key("çizil","VERB","PART_MIS",end="ADJ"))))==2)
    stem = key("başla","VERB","VOICE_CAUS","VN_MA","CASE_ABL",end="NOUN")
    long = key("başlat","VERB","VN_MA","CASE_ABL",end="NOUN")
    start = word("başlatmadan",stem,long)
    obj = word("onu",key("o","PRON","CASE_ACC"))
    before = word("önce",key("önce","ADV"))
    z = run([obj,start,before],1,"K13.1")
    check("Geçişlilik yeterli değil",z["full"]==[stem,long] and "nesne" in z["note"])
    check("Önce yok","nesne" not in run([obj,start],1,"K13.1")["note"])
    short = key("gör","VERB","VOICE_PASS","CONV_MADAN",end="ADV")
    other = key("görül","VERB","CONV_MADAN",end="ADV")
    z = run([word("3"),book,word("görülmeden",short,other)],2,"K13.4")
    check("Sayı iki okuma",z["full"]==[short,other] and "sayı" in z["note"])
    take = key("al","VERB","POLARITY_NEG","TAM_IMP","AGR_2_SING")
    name = key("al","VERB","VN_MA",end="NOUN")
    call = [obj,word("hesaba",key("hesap","NOUN","CASE_DAT")),word("alma",name,take),
            word("Ali",key("ali","PROPN")),word("”"),word("dedi",key("de","VERB","TAM_PAST","AGR_3_SING"))]
    def quote(seq):
        return run(seq,2,"K10.2")
    check("Hitap ve aktarım",quote(call)["proposal"]==[take])
    check("Ad yolunu sakla",quote(call)["full"]==[name,take])
    check("Aktarım yok",not quote(call[:-1])["proposal"])
    check("Özel ad yok",not quote(call[:3]+[book]+call[4:])["proposal"])
    check("Nesne yok",not quote([book]+call[1:])["proposal"])
    check("Tırnak yok",not quote(call[:4]+[word(",")]+call[5:])["proposal"])
    check("Öbek dışı",not quote(call[:-1]+[dict(call[-1],group=2)])["proposal"])
    one = key("gel","VERB","TAM_FUT","AGR_3_SING","COP_GENERAL")
    two = key("gel","VERB","TAM_FUT","COP_GENERAL","AGR_3_SING")
    check("Sıra çifti",order_pair([one,two]) and order_pair([two,one]))
    check("Farklı kişi",not order_pair([one,key("gel","VERB","TAM_FUT","COP_GENERAL","AGR_1_SING")]))
    check("Fiziksel yol korunur",run([word("gelecektir",one,two)],0,"K16.1")["full"]==[one,two])
    warn = dict(reason="tür",alternatives=[n])
    z = run([young],0,"K16.4",risk=warn,old=[a])
    check("Görev yalnız öneri",z["full"]==[a] and z["proposal"]==[n] and not z["applied"])
    check("Boş destek",run([young],0,"K12.2",names,old=[])["full"]==[])
    for title,opts,warning in (("Yabancı destek",[take],None),("Yabancı öneri",[a],dict(warn,alternatives=[take]))):
        try:
            run([young],0,"K16.4",old=opts,risk=warning)
        except ValueError:
            refused=True
        else:
            refused=False
        require(refused,title)
    check("Yabancı destek ve öneri reddi",True)
    return passed
