"""Dört dal ve önceki bağlar için yapay karşıtlıklar. Yalnız kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .koruma import extend
from experiments.p472_yuklem_niteleme.bag import inspect as inspect472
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
    period = (".",)
    teacher = ("Öğretmen",key("öğretmen","NOUN"))
    adv = ("çok",key("çok","ADV"))
    heard = key("duy","VERB","TAM_PAST","AGR_2_SING")
    homonym = key("duy","NOUN","COP_PAST","AGR_2_SING",end="VERB")
    question = ("mu",key("mi","PART"))
    item = ("duydun",homonym,heard)
    x = run([item,question])
    check("K09.4 · geçmiş",x["past"] and x["branch"]=="K09.4" and x["anchor"]=="x/1")
    check("K09.4 · fiil yolu",x["supported"]==[heard] and x["person"]=="2_SING")
    check("K09.4 · ek-fiil",role([("duydun",homonym),question]) is None)
    check("K09.4 · koşul",not run([adv,("duysa",key("duy","VERB","TAM_COND","AGR_3_SING"))],1)["past"])
    check("K09.4 · sol belirteç",run([adv,item],1)["anchor"]=="x/0")
    check("K09.4 · grup",role([item,question],cut=1) is None)
    check("K09.4 · tüm adaylar korundu",x["kept"]==[homonym,heard] and not x["applied"])
    obj = ("aracı",key("araç","NOUN","CASE_ACC"))
    cause = ("durdurdu",key("dur","VERB","VOICE_CAUS","TAM_PAST","AGR_3_SING"))
    causer = ("durdurdum",key("dur","VERB","VOICE_CAUS","TAM_PAST","AGR_1_SING"))
    x = run([teacher,obj,cause],2)
    check("K17.1 · ettiren",x["actor"]=="x/0" and x["branch"]=="K17.1")
    check("K17.1 · nesne",x["anchor"]=="x/1" and x["person"]=="3_SING")
    check("K17.1 · çatı ve zaman",x["past"] and x["past_keys"]==x["supported"])
    check("K17.1 · kişi eki",role([obj,causer],1)=="K17.1")
    check("K17.1 · kişi belirsiz",role([obj,cause],1) is None)
    check("K17.1 · nesne yok",role([teacher,cause],1) is None)
    check("K17.1 · nokta",role([obj,period,causer],2) is None)
    check("K17.1 · ayrı öbek",role([obj,causer],1,1) is None)
    loc = ("meydanında",key("meydan","NOUN","POSS_3_SING","CASE_LOC"))
    place = ("Kale",key("Kale","PROPN"))
    driver = ("Selin",key("Selin","PROPN"))
    comma = (",",)
    after = ("sonra",key("sonra","ADV"))
    check("K17.1 · yer adı",run([driver,place,loc,obj,cause],4)["actor"]=="x/0")
    check("K17.1 · ara zaman öbeği",run([driver,comma,place,after,comma,place,loc,obj,cause],8)["actor"]=="x/0")
    check("K17.1 · yalnız geçmiş",role([obj,("durdum",key("dur","VERB","TAM_PAST","AGR_1_SING"))],1)=="K09.4")
    event = ("toplantı",key("toplantı","NOUN"))
    was = ("yapıldı",key("yap","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING"))
    check("K17.2 · etkilenen",role([event,was],1)=="K17.2")
    check("K17.2 · kişi",run([event,was],1)["person"]=="3_SING")
    check("K17.2 · nesne rakibi",role([obj,was],1) is None)
    check("K17.2 · dış sınır",role([event,period,was],2) is None)
    gen = ("fiyatın",key("fiyat","NOUN","CASE_GEN"))
    emb = ("düşürüleceği",key("düş","VERB","VOICE_CAUS","VOICE_PASS","PART_FUT","POSS_3_SING",end="NOUN"))
    x = run([gen,emb],1)
    check("K17.2 · iki çatıda son ek",x["branch"]=="K17.2" and x["kind"]=="içerik")
    check("K17.2 · gelecek",not x["past"] and x["person"] is None)
    check("K17.2 · ilgi eksik",role([event,emb],1) is None)
    dress = ("giyindim",key("giy","VERB","VOICE_REFL","TAM_PAST","AGR_1_SING"))
    check("K17.3 · birinci kişi",role([dress])=="K17.3")
    check("K17.3 · geçmiş",run([dress])["past"])
    pron = ("Biz",key("biz","PRON"))
    ready = ("hazırlanıyoruz",key("hazırla","VERB","VOICE_REFL","TAM_PROG1","AGR_1_PLUR"))
    check("K17.3 · açık özne",run([pron,ready],1)["anchor"]=="x/0")
    check("K17.3 · kişi ayrımı",run([pron,dress],1)["anchor"] is None)
    check("K17.3 · şimdiki zaman",not run([pron,ready],1)["past"])
    no = ("hiç",key("hiç","ADV"))
    lie = ("yattı",key("yat","VERB","TAM_PAST","AGR_3_SING"))
    voice = key("kıpırda","VERB","VOICE_PASS","CONV_MAKSIZIN",end="ADV")
    gap = ("kıpırdanmaksızın",voice)
    x = run([no,gap,lie],1)
    check("K17.3 · yalnız bağlam",x["branch"]=="K17.3" and x["anchor"]=="x/2")
    check("K17.3 · edilgeni ödüllendirme",x["supported"]==[] and x["kept"]==[voice])
    check("K17.3 · baş eksik",role([no,gap],1) is None)
    check("K17.3 · arada nokta",role([no,gap,period,lie],1) is None)
    check("K17.3 · yalın hareket",role([no,("kıpırdamadan",key("kıpırda","VERB","CONV_MADAN",end="ADV")),lie],1) is None)
    def retry(s,i):
        return extend(s,i,inspect472(s,i,rules),rules)
    lack = ("sessiz",key("ses","NOUN","WITHOUT",end="ADJ"))
    heads = ("ortamlar",key("ortam","NOUN","NUMBER_PL"),key("ortam","NOUN","MAKE","PART_AOR",end="ADJ"))
    exist = ("var",key("var","NOUN"))
    check("P472 · çoğul baş",retry(seq([lack,heads,exist]),0)["anchor"]=="x/1")
    check("P472 · çoğul rakibi",retry(seq([lack,heads,exist]),1)["branch"] is None)
    check("P472 · normal baş",retry(seq([lack,event]),0)["anchor"]=="x/1")
    idea = ("beklentisi",key("beklenti","NOUN","POSS_3_SING"))
    s = seq([("A'nın",),("yüzde",key("yüzde","NOUN")),("5",),emb,idea])
    s[0].update(word=True,complete=True)
    check("P472 · ilgi yüzeyi",retry(s,3).get("partial_owner")=="x/0")
    check("P472 · aday üretme",not retry(s,3)["branch"] and not retry(s,3)["supported"])
    s[0]["complete"] = False
    check("P472 · eksik tarama",not retry(s,3).get("partial_owner"))
    return passed
