"""Dört dal ve önceki bağlar için yapay karşıtlıklar. Yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .koruma import repair_time, next_event, imperative_homonym, distant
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
    cond = ("gelse",key("gel","VERB","TAM_COND","AGR_3_SING"))
    cop = ("evdeyse",key("ev","NOUN","CASE_LOC","COP_COND","AGR_3_SING",end="VERB"))
    action = ("giderim",key("git","VERB","TAM_AOR","AGR_1_SING"))
    period,comma = (".",),(",",)
    de = ("de",key("de","CONJ"))
    check("K09.3 · ayrı yargı",run([cond,action])["anchor"]=="x/1")
    check("K09.3 · ödünleme",run([cond,de,action])["kind"]=="ödünleme")
    check("K09.3 · ek-fiil",role([cop,action]) is None)
    check("K09.3 · sonuçsuz",role([cond]) is None)
    check("K09.3 · sınır",role([cond,period,action]) is None)
    check("K09.3 · öbek",role([cond,action],cut=1) is None)
    inf = ("okumak",key("oku","VERB","INF_MAK",end="NOUN"))
    marker = ("zorunda",key("zor","NOUN","POSS_3_SING","CASE_LOC"))
    first = ("zorundayım",key("zor","NOUN","POSS_3_SING","CASE_LOC","COP_PRESENT","AGR_1_SING",end="VERB"))
    aux = ("kaldık",key("kal","VERB","TAM_PAST","AGR_1_PLUR"))
    me = ("ben",key("ben","PRON"))
    x = run([inf,marker,aux],1)
    check("K10.1 · zorunluluk",x["branch"]=="K10.1" and x["anchor"]=="x/0" and x["secondary"]=="x/2")
    check("K10.1 · yalnız ilişki",not x["supported"] and x["kept"]==[marker[1]])
    check("K10.1 · kişi",x["person"]=="1_PLUR")
    check("K10.1 · yüklem",run([me,inf,first],2)["subject"]=="1_SING")
    check("K10.1 · kişi uyuşmaz",role([me,inf,marker,aux],2) is None)
    check("K10.1 · eksilti",run([inf,marker,period],1)["person"]=="3_SING")
    check("K10.1 · mastar yok",role([me,first],1) is None)
    check("K10.1 · yalın kal",role([inf,aux],1) is None)
    check("K10.1 · bağı kopuk",role([inf,marker,aux],1,1) is None)
    act = ("dans",key("dans","NOUN"))
    now = ("ederken",key("et","VERB","TAM_AOR","CONV_KEN",end="ADV"))
    obj = ("bunu",key("bu","PRON","CASE_ACC"))
    price = ("lira",key("lira","NOUN"))
    dat = ("hesaba",key("hesap","NOUN","CASE_DAT"))
    take = ("aldı",key("al","VERB","TAM_PAST","AGR_3_SING"))
    check("K10.2 · ad ve yan yargı",role([act,now,action],1)=="K10.2")
    check("K10.2 · fiyat",role([price,now,action],1) is None)
    check("K10.2 · salt komşuluk",role([act,now],1) is None)
    check("K10.2 · ilave tümleç",role([obj,act,now],2)=="K10.2")
    check("K10.2 · nesneli",role([obj,dat,take],2)=="K10.2")
    check("K10.2 · kopuk nesne",role([obj,period,dat,take],3) is None)
    check("K10.2 · fiziksel yön",role([obj,("eve",key("ev","NOUN","CASE_DAT")),take],2) is None)
    check("K10.2 · nesne yok",role([dat,take],1) is None)
    mad = ("gülmeden",key("gül","VERB","CONV_MADAN",end="ADV"))
    able = ("edemedi",key("et","VERB","ABILITY","POLARITY_NEG","TAM_PAST","AGR_3_SING"))
    part = ("duramayan",key("dur","VERB","ABILITY","POLARITY_NEG","PART_AN",end="ADJ"))
    stop = ("durabilmek",key("dur","VERB","ABILITY","INF_MAK",end="NOUN"))
    limit = ("olanaksızdı",key("olanak","NOUN","WITHOUT","COP_PAST","AGR_3_SING",end="VERB"))
    check("K13.5 · edemedi",role([mad,able])=="K13.5")
    check("K13.5 · sıfat-fiil",role([mad,part])=="K13.5")
    check("K13.5 · üst olumsuzluk",run([mad,stop,de,limit])["secondary"]=="x/3")
    check("K13.5 · olanaksızlık yok",role([mad,stop]) is None)
    check("K13.5 · uzak sınır",role([mad,stop,period,limit]) is None)
    check("K13.5 · başka fiil",role([mad,("yapamaz",key("yap","VERB","ABILITY","POLARITY_NEG","TAM_AOR","AGR_3_SING"))]) is None)
    check("K13.5 · başka öbek",role([mad,part],cut=1) is None)
    drink = ("için",key("iç","VERB","TAM_IMP","AGR_2_PLUR"),key("için","ADP"))
    check("P469 · ilgeç",imperative_homonym(seq([inf,drink]),1,[drink[1]]))
    check("P469 · gerçek emir",not imperative_homonym(seq([obj,drink]),1,[drink[1]]))
    adj = ("emin",key("em","VERB","TAM_IMP","AGR_2_PLUR"),key("emin","ADJ"))
    be = ("olun",key("ol","VERB","TAM_IMP","AGR_2_PLUR"))
    check("P469 · yardımcı",next_event(seq([adj,be]),0,[adj[1]])==[be[1]])
    past = ("etti",key("et","VERB","TAM_PAST","AGR_3_SING"))
    check("P469 · uzun sıra",distant(seq([mad,comma,act,comma,act,past]),0)[0]==5)
    check("P469 · arada yargı",distant(seq([mad,comma,action,comma,act,past]),0)[0] is None)
    old = dict(branch="K12.1",anchor="x/3")
    check("P468 · bulunma",repair_time(seq([now,cop,comma,action]),0,old)["anchor"]=="x/1")
    relative = ("kaldığım",key("kal","VERB","PART_DIK","POSS_1_SING",end="ADJ"))
    day = ("gün",key("gün","NOUN"))
    check("P468 · zaman adı",repair_time(seq([now,relative,day,action]),0,old)["anchor"]=="x/1")
    check("P468 · başka ad",repair_time(seq([now,relative,act,action]),0,old)==old)
    return passed
