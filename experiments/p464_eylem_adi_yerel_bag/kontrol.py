"""Yapay sınamaları yalnız kullanıcı koşusu çağırır."""
import json

from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p463_yerel_bag.bag import inspect
from .bag import batch, reconcile
from .hazirla import require


def tests():
    rules = Rules()
    passed = []

    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)

    def key(stem,kind,tags=(),end=None):
        return json.dumps([stem,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)

    def token(raw,kind,*tags):
        return raw,[key(raw,kind,tags)]

    def ambiguous(stem):
        return stem+"me",[key(stem,"VERB",["VN_MA"],"NOUN"),
                          key(stem,"VERB",["POLARITY_NEG","TAM_IMP","AGR_2_SING"])]

    def doc(seq,code="X",group="g",deny=None,bad=None,br=None):
        raw = ""
        units = []
        for i,(s,keys) in enumerate(seq):
            if i:
                raw += "\n" if i==br else " "
            units.append(dict(raw=s,index=i,word=bool(keys),kind="WORD" if keys else "PUNCTUATION",
                         start=len(raw),end=len(raw)+len(s),group=None if i==deny else 0,
                         address=code+"/"+str(i),keys=keys,complete=bool(keys) and i!=bad))
            raw += s
        return dict(code=code,text=raw,doc=group,order=1,units=units)

    def one(seq,i=0,m="ortak",**kwargs):
        item = next(batch([doc(seq,**kwargs)],rules))
        return item["results"].get(i,{}).get(m,{"role":"outside"})

    def role(*args,**kwargs):
        return one(*args,**kwargs)["role"]

    def pair(seq, second, **kwargs):
        return [role(seq,i,**kwargs) for i in (0,second)]

    ve = token("ve","CONJ")
    choice = token("veya","CONJ")
    adv = token("tekrar","ADV")
    x, y = ambiguous("sil"), ambiguous("ekle")
    head = token("işlemleri","NOUN","NUMBER_PL","POSS_3_SING","CASE_ACC")
    second_person = token("işlemin","NOUN","POSS_2_SING")
    plain = token("işlem","NOUN")
    gen = ("eklemenin",[key("ekle","VERB",["VN_MA","CASE_GEN"],"NOUN")])
    gens = ("eklemelerin",[key("ekle","VERB",["VN_MA","NUMBER_PL","CASE_GEN"],"NOUN")])
    required = ("gerektiğinde",[key("gerek","VERB",["PART_DIK","POSS_3_SING","CASE_LOC"],"NOUN")])
    warn = token("Sakın","ADV")
    plural = ("silmeyin",[key("sil","VERB",["POLARITY_NEG","TAM_IMP","AGR_2_PLUR"])])
    other = ("eklemeyin",[key("ekle","VERB",["POLARITY_NEG","TAM_IMP","AGR_2_PLUR"])])
    end, comma = (".",[]),(",",[])
    names = [x,ve,y,head]
    check("İyelikli ad",role([x,head])=="K08.2")
    check("Yalın ad yeterli değil",role([x,plain])=="defer")
    check("Ad yolunda emir yok",one([x,head])["supported"]==x[1][:1])
    check("Tekil emir belirsiz",role([x,end])=="defer")
    check("Açık yasak",role([warn,x,end],1)=="K08.3")
    check("Emir yolunda ad yok",one([warn,x,end],1)["supported"]==x[1][1:])
    check("Çoğul hitap",role([plural,end])=="K08.3")
    check("Olumlu emir dışarıda",role([token("sil","VERB","TAM_IMP","AGR_2_SING"),end])=="outside")
    check("İki işlem adı",pair(names,2)==["K08.2","K08.2"])
    check("Önce ilk öge belirsiz",role(names,m="yerel")=="defer")
    check("İkinci öge yerel dayanak",role(names,2,m="yerel")=="K08.2")
    check("Ortak baş adresi",one(names)["links"][0]["anchor"]["index"]==3)
    check("Ortak başta iki ayrı kişi",role([x,ve,y,second_person])=="defer")
    check("İlgi ekli ikinci işlem",role([x,choice,gen,head])=="K08.2")
    check("Çoğul ilgi",role([x,ve,gens,head])=="K08.2")
    check("Araya zarf girer",role([x,choice,adv,gen,head])=="K08.2")
    check("İki aracı aşma",role([x,ve,adv,adv,gen,head])=="defer")
    check("İlgi tek başına yetmez",role([x,choice,gen,end])=="defer")
    check("Sıradan adla eşleme yok",role([x,ve,plain,head])=="defer")
    check("Bağlaç yolu gerekli",role([x,token("ve","NOUN"),y,head])=="defer")
    check("Baş yok",role([x,ve,y,end])=="defer")
    check("Virgül sınırı",role([x,ve,y,comma,head])=="defer")
    check("Satır sonu sınırı",role(names,br=3)=="defer")
    check("Eksik aday sınırı",role(names,bad=2)=="defer")
    check("Korunan bağlaç",role(names,deny=1)=="defer")
    check("Korunan baş",role(names,deny=3)=="defer")
    check("Korunan ilk öge",role(names,deny=0)=="outside")
    check("Çift çoğul emir",pair([plural,ve,other,end],2)==["K08.3","K08.3"])
    prohibitions = [warn,x,ve,y,end]
    check("Yasak ilk öge",role(prohibitions,1)=="K08.3")
    check("Yasak ikinci öge",role(prohibitions,3)=="K08.3")
    check("Noktalama uyarıyı keser",role([warn,comma,x,ve,y,end],2)=="defer")
    check("Tutarsız ek dizisi",role([token("yanlış","VERB","TAM_IMP","POLARITY_NEG","AGR_2_SING")])=="outside")
    check("Olumsuz eylem adı",role([token("onun","PRON","CASE_GEN"),
        ("görmemesi",[key("gör","VERB",["POLARITY_NEG","VN_MA","POSS_3_SING"],"NOUN")]),
        token("için","ADP")],1)=="K08.4")
    need = [adv,x,required]
    def parallel(ref, target=need):
        docs = list(batch([doc(target),ref],rules))
        return docs[0]["results"][1]["ortak"]["role"]
    check("Gerek tek başına yetmez",role(need,1)=="defer")
    check("Bağımsız paralel işlem",parallel(doc([adv,x,head],"Y"))=="K08.1")
    check("Eşgüdümden destek",parallel(doc([adv,*names],"Y"))=="K08.1")
    check("Belge sınırı",parallel(doc([adv,x,head],"Y","b"))=="defer")
    check("Zarf farklı",parallel(doc([token("hemen","ADV"),x,head],"Y"))=="defer")
    check("İşlem farklı",parallel(doc([adv,y,head],"Y"))=="defer")
    check("Aynı bağlamdan kanıt türetme",parallel(doc(need,"Y"))=="defer")
    check("İşlemden önce satır sonu",parallel(doc([adv,x,head],"Y",br=1))=="defer")
    check("Başka fiilimsi",parallel(doc([adv,x,head],"Y"),[adv,x,("geldiğinde",
          [key("gel","VERB",["PART_DIK","POSS_3_SING","CASE_LOC"],"NOUN")])])=="defer")

    def linked(seq,i=0,mode="ortak"):
        d = next(batch([doc(seq)],rules))
        prior = inspect(d["units"],i,set(rules.controls),rules)
        return reconcile(prior,d["units"],d["results"],mode,rules)
    linked_names = [adv,*names]
    z = linked(linked_names)
    check("İki emri ad öbeğinden ayır",z and z["kind"]=="eylem_adi" and z["anchor"]=="X/4")
    check("Yerel baş adresi",z["head"]=="X/1" and z["peer"]=="X/3")
    check("İki eylem adı yolu",z["head_keys"]==x[1][:1] and z["peer_keys"]==y[1][:1])
    check("İlk koşulda tek yan yeterli değil",linked(linked_names,mode="yerel")["kind"]=="ertele")
    check("İki emir korunur",linked([warn,x,ve,y,end])["kind"]=="cekimli")
    check("Önceki çekimli bağlantı",linked([token("gel","VERB","TAM_AOR","AGR_3_SING"),choice,
          adv,token("git","VERB","TAM_AOR","AGR_3_SING"),end],2)["kind"]=="cekimli")
    check("Belirsiz iki emir",linked([adv,x,ve,y,end])["kind"]=="ertele")
    check("Yalnız ilişki",not z["applied"])
    return passed
