"""Kullanıcının koşusunda çalıştırılacak yapay karşıtlıklar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect, window
from .koruma import extend
from .hazirla import require


def tests():
    rules, passed = Rules(), []
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def seq(words,sid="x.5",cut=None):
        return [dict(address=f"{sid}/{i}",raw=w,word=bool(keys),aligned=True,keys=keys,complete=bool(keys),
                     group=int(cut is not None and i>=cut)) for i,(w,*keys) in enumerate(words)]
    def run(words,i=0,book=None,cut=None):
        return inspect(seq(words,cut=cut),i,list(window(book or {},"x.5")),rules)
    def role(*args,**kw):
        return run(*args,**kw)["branch"]
    title = ("Başkan",key("başkan","NOUN"))
    given = ("Ayşe",key("ayşe","PROPN"))
    alt = ("Ece",key("ece","PROPN"))
    material,proper = key("demir","NOUN"),key("demir","PROPN")
    surname = ("Demir",material,proper)
    gates = ("kapılar",key("kapı","NOUN","NUMBER_PL"))
    dot,comma = (".",),(",",)
    said = ("dedi",key("de","VERB","TAM_PAST","AGR_3_SING"))
    trio = [title,given,surname]
    v = run(trio,2)
    check("K02.1 · unvan",v["branch"]=="K02.1" and v["bridge"]=="x.5/0")
    check("K02.1 · diğer ad",v["anchor"]=="x.5/1" and v["supported"]==[proper])
    check("K02.1 · ilk ad",run(trio,1)["anchor"]=="x.5/2")
    check("K02.1 · aday koruma",v["kept"]==[material,proper] and not v["applied"])
    check("K02.1 · öbek sınırı",role(trio,2,cut=2) is None)
    check("K02.1 · kurum",role(trio+[("Vakfı",key("vakıf","NOUN","POSS_3_SING"))],2) is None)
    check("K02.1 · baş harf",role([surname,dot]) is None)
    check("K02.1 · tanıksız çift",role([given,surname],1) is None)
    phrase = [surname,comma,said,dot]
    book = {"x.4":seq(trio,"x.4")}
    check("K02.1 · önceki cümle",run(phrase,book=book)["anchor"]=="x.4/2")
    check("K02.1 · belge dışı",role(phrase,book={"y.4":seq(trio,"y.4")}) is None)
    check("K02.1 · eksik cümle",role(phrase,book={"x.3":seq(trio,"x.3")}) is None)
    check("K02.1 · gelecek cümle",role(phrase,book={"x.6":seq(trio,"x.6")}) is None)
    check("K02.1 · farklı kişiler",role(phrase,book=dict(book,**{"x.3":seq([title,alt,surname],"x.3")})) is None)
    check("K02.1 · bildirim yok",role([surname,comma,dot],book=book) is None)
    empty = seq([given,("Demir’e",),("ait",key("ait","ADJ"))])
    empty[1].update(word=True,complete=True)
    v = inspect(empty,1,[],rules)
    check("K02.1 · adaysız adres",v["branch"]=="K02.1" and not v["kept"] and not v["supported"])
    empty[1]["complete"] = False
    check("K02.1 · eksik arama",not inspect(empty,1,[],rules)["branch"])
    v = run([surname,gates],book=book)
    check("K02.2 · malzeme",v["branch"]=="K02.2" and v["supported"]==[material])
    check("K02.2 · baş",v["anchor"]=="x.5/1" and not v["bridge"])
    check("K02.2 · yalnız çoğul",role([("Ahmet",key("ahmet","NOUN")),gates]) is None)
    help_word = ("Yardım",key("yardım","NOUN"),key("yar","VERB","TAM_PAST","AGR_1_SING"))
    ask = ("ister",key("iste","VERB","TAM_AOR","AGR_3_SING"))
    check("K02.2 · yargı rakibi",run([help_word,ask])["supported"]==[help_word[1]])
    check("K02.2 · ayrı grup",role([help_word,ask],cut=1) is None)
    check("K02.2 · araç",role([help_word,("Menüsü",key("menü","NOUN","POSS_3_SING"))]) is None)
    check("K02.2 · öbek",role([help_word,("dosyası",key("dosya","NOUN","POSS_3_SING"))])=="K02.2")
    check("K02.2 · küçük harf",role([("yardım",help_word[1]),ask]) is None)
    check("K02.2 · hava",role([("Kar",key("kar","NOUN")),("yağdı",key("yağ","VERB","TAM_PAST","AGR_3_SING"))])=="K02.2")
    poss = key("parça","NOUN","POSS_3_SING")
    part = ("parçası",poss)
    section = ("kısmı",key("kısım","NOUN","POSS_3_SING"),key("kısım","NOUN","CASE_ACC"))
    one = ("bir",key("bir","ADJ"))
    owner = ("Evin",key("ev","NOUN","CASE_GEN"))
    earlier = {"x.4":seq([gates,dot],"x.4")}
    v = run([one,section],1,earlier)
    check("K06.1 · önceki çoğul",v["branch"]=="K06.1" and v["anchor"]=="x.4/0")
    check("K06.1 · iyelik",v["supported"]==[section[1]] and v["kind"]=="örtük")
    check("K06.1 · bir yetmez",role([one,part],1) is None)
    check("K06.1 · iki bütün",role([one,part],1,{"x.4":seq([gates,gates],"x.4")}) is None)
    check("K06.1 · açık",run([owner,one,part],2)["kind"]=="açık")
    pair = [owner,one,part,comma,one,section,("ise",key("ise","CONJ"))]
    check("K06.1 · ortak bütün",run(pair,5)["anchor"]=="x.5/0" and run(pair,5)["bridge"]=="x.5/2")
    check("K06.1 · öbek",role(pair,5,cut=3) is None)
    check("K06.1 · yalın parça",role([part,dot]) is None)
    pick = ("seçin",key("seç","VERB","TAM_IMP","AGR_2_PLUR"))
    check("K06.2 · nesne",run([section,pick])["supported"]==[section[2]])
    check("K06.2 · emir",role([one,section,pick],1)=="K06.2")
    check("K06.2 · ertele",role([one,section,pick],1,earlier) is None)
    check("K06.2 · edilgen",role([section,("seçildi",key("seç","VERB","VOICE_PASS","TAM_PAST","AGR_3_SING"))]) is None)
    check("K06.2 · nokta",role([section,dot,pick]) is None)
    check("K06.2 · dış öbek",role([section,pick],cut=1) is None)
    loc = ("daralttığınızda",key("daral","VERB","VOICE_CAUS","PART_DIK","POSS_2_PLUR","CASE_LOC",end="NOUN"))
    check("K06.2 · bulunma ekli eylem",role([section,loc])=="K06.2")
    link = ("veya",key("veya","CONJ"))
    obj = ("kapıyı",key("kapı","NOUN","CASE_ACC"))
    check("K06.2 · ikinci nesne",run([section,link,obj,pick])["bridge"]=="x.5/2")
    check("K06.2 · ikinci eylem",run([section,pick,link,pick])["bridge"]=="x.5/3")
    check("K06.2 · sözcük arası",run([section,("hemen",key("hemen","ADV")),pick])["anchor"]=="x.5/2")
    old = dict(branch="K09.4",supported=[],applied=False)
    inc = ("arttırdım",key("arttır","VERB","TAM_PAST","AGR_1_SING"))
    v = extend(seq([obj,inc]),1,old)
    check("P473 · ettirgen bağlam",v["context_hint"]["branch"]=="K17.1" and v["branch"]==old["branch"])
    check("P473 · nesnesiz",extend(seq([inc]),0,old)==old)
    self_act = ("hazırlanıyorum",key("hazır","ADJ","A_ACQUIRE","TAM_PROG1","AGR_1_SING",end="VERB"),
                key("hazırla","VERB","VOICE_PASS","TAM_PROG1","AGR_1_SING"))
    h = extend(seq([self_act]),0,old)["context_hint"]
    check("P473 · dönüşlü olasılığı",h["branch"]=="K17.3" and not h["supported"])
    check("P473 · eyleyen",extend(seq([("tarafından",key("taraf","NOUN")),self_act]),1,old)==old)
    check("P473 · kayıt koruma","context_hint" not in old and not h["applied"])
    return passed
