"""Dört dal ve P467 için yapay karşıtlıklar. Yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .koruma import extend
from .hazirla import require


def tests():
    rules, passed = Rules(), []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def seq(words, cut=None):
        return [dict(address=f"x/{i}",raw=w,word=bool(keys),aligned=True,keys=keys,complete=bool(keys),
                     group=int(cut is not None and i>=cut)) for i,(w,*keys) in enumerate(words)]
    def run(words,i=0,cut=None):
        return inspect(seq(words,cut),i,rules)
    def role(*args,**kw):
        return run(*args,**kw)["branch"]
    motion = ("geldi",key("gel","VERB","TAM_PAST","AGR_3_SING"))
    target = ("eve",key("ev","NOUN","CASE_DAT"))
    aor = key("git","VERB","TAM_AOR","CONV_KEN",end="ADV")
    other = key("gider","NOUN","COP_WHILE",end="ADV")
    ken = ("giderken",other,aor)
    period, comma = (".",),(",",)
    v = run([target,ken,motion],1)
    check("K12.1 · yön",v["branch"]=="K12.1" and v["supported"]==[aor])
    check("K12.1 · sağ yüklem",v["anchor"]=="x/2")
    check("K12.1 · önceki yüklem",run([motion,target,ken],2)["anchor"]=="x/0")
    check("K12.1 · nokta",role([target,ken,period,motion],1) is None)
    check("K12.1 · öbek",role([target,ken,motion],1,2) is None)
    check("K12.1 · çerçeve yok",role([ken,motion]) is None)
    check("K12.1 · yüklem yok",role([target,ken],1) is None)
    check("K12.1 · ek sırası",role([target,("x",key("x","VERB","CONV_KEN","TAM_AOR",end="ADV")),motion],1) is None)
    check("K12.1 · belirtme",role([("kitabı",key("kitap","NOUN","CASE_ACC")),
          ("okurken",key("oku","VERB","TAM_AOR","CONV_KEN",end="ADV")),motion],1)=="K12.1")
    cop = key("çocuk","NOUN","COP_WHILE",end="ADV")
    conv = key("çocuk","NOUN","CONV_KEN",end="ADV")
    state = ("çocukken",cop,conv)
    check("K12.2 · ad durumu",role([state,motion])=="K12.2")
    check("K12.2 · fiziksel ayrım",run([state,motion])["supported"]==[cop])
    check("K12.2 · yalnız kaynak biçimi",run([("çocukken",conv),motion])["supported"]==[])
    check("K12.2 · sıfat",role([("gençken",key("genç","ADJ","COP_WHILE",end="ADV")),motion])=="K12.2")
    check("K12.2 · belirsiz zaman",role([state,period]) is None)
    check("K12.2 · tek virgül",role([state,comma,motion])=="K12.2")
    check("K12.2 · iki virgül",role([state,comma,comma,motion]) is None)
    ip = key("kay","VERB","CONV_IP",end="ADV")
    noun = key("kayıp","NOUN")
    ambiguous = ("kayıp",noun,ip,key("kayıp","ADJ"))
    check("K14.1 · hareket",role([ambiguous,motion])=="K14.1")
    check("K14.1 · yalnız zarf-fiil",run([ambiguous,motion])["supported"]==[ip])
    check("K14.1 · bitişik söz",role([ambiguous,comma,motion]) is None)
    check("K14.1 · çekim gerekli",role([ambiguous,("gel",key("gel","VERB"))]) is None)
    check("K14.1 · hareket sınırı",role([ambiguous,("yazdı",key("yaz","VERB","TAM_PAST","AGR_3_SING"))]) is None)
    adj = ("büyük",key("büyük","ADJ"))
    det = ("bir",key("bir","DET"))
    check("K14.2 · sıfat",role([adj,ambiguous],1)=="K14.2")
    check("K14.2 · belirleyici",run([adj,det,ambiguous],2)["anchor"]=="x/0")
    check("K14.2 · ad yolu",run([adj,ambiguous],1)["supported"]==[noun])
    check("K14.2 · ad yüklemi ayrı",role([adj,("kayıptır",key("kayıp","NOUN","COP_GENERAL","AGR_3_SING",end="VERB"))],1) is None)
    check("K14.2 · yalnız belirleyici",role([det,ambiguous],1) is None)
    check("K14.2 · çoğul iyelik",role([adj,("zararlarımız",key("zarar","NOUN","NUMBER_PL","POSS_1_PLUR"))],1)=="K14.2")

    def retry(words,branch,cut=None):
        units = seq(words,cut)
        old = dict(branch=None,forms={"K09.1":[],"K09.2":[],branch:units[-1]["keys"]})
        return extend(units,len(units)-1,old,rules)["branch"]
    one = ("elma",key("elma","NOUN"))
    two = ("armut",key("armut","NOUN"))
    opt = ("alayım",key("al","VERB","TAM_OPT","AGR_1_SING"))
    check("K09.1 · eksiz nesneler",retry([one,comma,two,opt],"K09.1")=="K09.1")
    check("K09.1 · nesnesiz fiil",retry([one,comma,two,("gideyim",key("git","VERB","TAM_OPT","AGR_1_SING"))],"K09.1") is None)
    check("K09.1 · tek ad",retry([two,opt],"K09.1") is None)
    check("K09.1 · grup sınırı",retry([one,comma,two,opt],"K09.1",2) is None)
    subject = ("Ben",key("ben","PRON"))
    duration = ("yıllık",key("yıl","NOUN","FOR",end="ADJ"))
    pred = ("ustayım",key("usta","NOUN","COP_PRESENT","AGR_1_SING",end="VERB"))
    check("K09.2 · sayı ve süre",retry([subject,("12",),duration,det,pred],"K09.2")=="K09.2")
    check("K09.2 · sayı yerine nokta",retry([subject,period,duration,det,pred],"K09.2") is None)
    check("K09.2 · süre yok",retry([subject,("12",),adj,det,pred],"K09.2") is None)
    check("K09.2 · başka sınır",retry([subject,("12",),duration,period,det,pred],"K09.2") is None)
    return passed
