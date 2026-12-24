"""Dört dal ve P468 için yapay karşıtlıklar. Yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from experiments.p468_zaman_eylem_zinciri.bag import inspect as original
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
    nominal = key("oku","VERB","VN_MA","CASE_ABL",end="NOUN")
    converb = key("oku","VERB","CONV_MADAN",end="ADV")
    item = ("okumadan",nominal,converb)
    once = ("önce",key("önce","ADV"))
    later = ("sonra",key("sonra","ADV"))
    plain = ("kitap",key("kitap","NOUN"))
    obj = ("kitabı",key("kitap","NOUN","CASE_ACC"))
    alt = ("veya",key("veya","CONJ"))
    end = ("kapattı",key("kapa","VERB","VOICE_CAUS","TAM_PAST","AGR_3_SING"))
    command = ("kapatın",key("kapa","VERB","VOICE_CAUS","TAM_IMP","AGR_2_PLUR"))
    comma,period = (",",),(".",)
    x = run([item,once,comma,obj,command])
    check("K13.1 · birim ve olay",x["branch"]=="K13.1" and x["anchor"]=="x/1" and x["event"]=="x/4")
    check("K13.1 · ayrılma",x["supported"]==[nominal] and x["kept"]==[nominal,converb])
    check("K13.1 · ortak sonra",run([item,once,alt,later,end])["frame"]=="x/3")
    check("K13.1 · kopuk sonra",role([item,once,alt,plain,end]) is None)
    check("K13.1 · bağımsız önce",role([item,comma,once,end]) is None)
    check("K13.1 · öbek",role([item,once,end],cut=2) is None)
    check("K13.1 · nokta",role([item,once,period,end]) is None)
    check("K13.1 · eylem yok",role([item,once,plain]) is None)
    check("K13.1 · yalnız biçim",role([item,("önce",key("ön","NOUN")),end]) is None)
    x = run([("okumadan",converb),once,end])
    check("K13.1 · yol eksik",x["branch"]=="K13.1" and not x["supported"])
    source = ("kaynaklandığını",key("kaynakla","VERB","VOICE_PASS","PART_DIK","POSS_3_SING","CASE_ACC",end="NOUN"))
    future = ("gelecek",key("gel","VERB","PART_FUT",end="ADJ"))
    dat = ("gelire",key("gelir","NOUN","CASE_DAT"))
    check("K13.2 · kaynak",run([item,source])["supported"]==[nominal])
    check("K13.2 · kaynak ortacı",role([item,future,dat])=="K13.2")
    check("K13.2 · hâl eksik",role([item,future,plain]) is None)
    check("K13.2 · grup",role([item,source],cut=1) is None)
    noun = ("dinleme",key("dinle","VERB","VN_MA",end="NOUN"))
    avoid = ("kaçındı",key("kaçın","VERB","TAM_PAST","AGR_3_SING"))
    check("K13.2 · eşgüdüm",role([noun,alt,item,avoid],2)=="K13.2")
    check("K13.3 · atlanan iş",run([item,obj,end])["supported"]==[converb])
    check("K13.3 · virgül",role([item,comma,end])=="K13.3")
    check("K13.3 · eksik eylem",role([item,plain]) is None)
    check("K13.3 · emir",role([item,command]) is None)
    check("K13.3 · başka zaman",role([item,later,end]) is None)
    check("K13.3 · iç sınır",role([item,("ama",key("ama","CONJ")),end]) is None)
    check("K13.3 · örtük zaman",role([item,("çoktan",key("çoktan","ADV")),end]) is None)
    unable = ("yapamam",key("yap","VERB","ABILITY","POLARITY_NEG","TAM_AOR","AGR_1_SING"))
    neg = ("yapmadı",key("yap","VERB","POLARITY_NEG","TAM_PAST","AGR_3_SING"))
    check("K13.4 · olumsuz yeterlik",role([item,obj,unable])=="K13.4")
    check("K13.4 · salt olumsuz",role([item,neg]) is None)
    check("K13.4 · önce üstün",role([item,once,unable])=="K13.1")
    check("K13.4 · cümle",role([item,period,unable]) is None)
    check("K13.4 · virgül",role([item,comma,unable]) is None)
    idiom = ("edemiyor",key("et","VERB","ABILITY","POLARITY_NEG","TAM_PROG1","AGR_3_SING"))
    inf = ("durabilmek",key("dur","VERB","ABILITY","INF_MAK",end="NOUN"))
    limit = ("olanaksızdı",key("olanak","NOUN","WITHOUT","COP_PAST","AGR_3_SING",end="VERB"))
    check("K13.5 · edemiyor",role([item,idiom])=="K13.5")
    check("K13.5 · olanaksızlık",role([item,inf,("de",key("de","CONJ")),limit])=="K13.5")
    check("K13.5 · kalıp eksik",role([item,inf,plain]) is None)
    check("K13.5 · sınır",role([item,inf,period,limit]) is None)
    check("Aday · başka ek",role([("okumaksızın",key("oku","VERB","CONV_MAKSIZIN",end="ADV")),end]) is None)
    check("Aday · olumsuz kök adı",role([("yemeden",key("yeme","NOUN","CASE_ABL")),end]) is None)
    check("Aday · ters sıra",role([("okumadan",key("oku","VERB","CASE_ABL","VN_MA",end="NOUN")),once,end]) is None)
    target = ("eve",key("ev","NOUN","CASE_DAT"))
    ken = ("giderken",key("git","VERB","TAM_AOR","CONV_KEN",end="ADV"))
    weak = ("sola",key("sol","NOUN","CASE_DAT"),key("sol","VERB","TAM_OPT","AGR_3_SING"))
    def retry(words):
        units = seq([target,ken]+words)
        old = original(units,1,rules)
        return extend(units,1,old,rules)
    check("P468 · istek rakibi",retry([weak,end])["anchor"]=="x/3")
    check("P468 · güçlü bağ",retry([end,weak,end])["anchor"]=="x/2")
    check("P468 · arada sınır",retry([weak,period,end])["anchor"]=="x/2")
    check("P468 · çoğul emir",retry([command])["anchor"]=="x/2")
    check("P468 · eksik eylem",retry([plain])["anchor"] is None)
    return passed
