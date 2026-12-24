"""Yalnız kullanıcı koşusunda. Sınırlar ve önceki kararlar için küçük karşılaştırmalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import evaluate, successor, govern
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
    def run(words,i=0,more=(),cut=None,prior=None):
        units = seq(words,cut=cut)
        v = units[i]
        old = dict(position=v["address"],raw=v["raw"],kept=v["keys"],branch=None,
                   reason="önce",frame=None,anchor=None,anchor_keys=[],supported=[],applied=False)
        if prior is not None:
            old.update(branch="K12.1",anchor=units[prior]["address"],anchor_keys=units[prior]["keys"])
        return evaluate(units,i,old,seq(more,"z.2"),rules)
    def link(*args,**kw):
        return run(*args,**kw)[1]["anchor"]
    ken = key("oku","VERB","TAM_AOR","CONV_KEN",end="ADV")
    read = ("Okurken",ken,key("okur","NOUN","COP_WHILE",end="ADV"))
    came = ("geldim",key("gel","VERB","TAM_PAST","AGR_1_SING"))
    choose = ("seçin",key("seç","VERB","TAM_IMP","AGR_2_PLUR"))
    strong = ("duydum",key("duy","VERB","TAM_PAST","AGR_1_SING"))
    weak = ("sola",key("sol","VERB","TAM_OPT","AGR_3_SING"))
    only = ("oku",key("oku","VERB","TAM_IMP","AGR_2_SING"))
    gate = ("kapı",key("kapı","NOUN"))
    noun = ("resimleri",key("resim","NOUN","NUMBER_PL","CASE_ACC"))
    comma,period,q = (",",),(".",),('"',)
    here,full = run([read,came])
    check("Fiil yolu",here["supported"]==[ken])
    check("Adaylar",len(full["kept"])==2 and not full["applied"])
    check("Tek cümle",here==full and link([read,came])=="z.1/1")
    check("Açık nesne",link([noun,read,came],1)=="z.1/2")
    check("Çoğul emir",link([read,noun,choose])=="z.1/2")
    check("Tekil yalın emir",not link([read,only]))
    check("Yalnız istek",not link([read,weak]))
    check("Eski zayıf baş",link([read,weak,came],prior=1)=="z.1/2")
    check("Güçlü başı koru",link([read,came,strong,period],prior=1)=="z.1/1")
    check("Bağ yok",not link([read,gate]))
    check("Nokta",not link([read,period,came]))
    check("Grup sonu",not link([read,came],cut=1))
    check("Bağlaç",not link([read,("fakat",key("fakat","CONJ")),came]))
    check("Virgüller",link([read,comma,gate,comma,noun,came])=="z.1/5")
    check("Durum",not link([("çocukken",key("çocuk","NOUN","COP_WHILE",end="ADV")),came]))
    check("Eksik aday",not link([("Okurken",),came]))
    check("Diğer zarf",not link([("okuyup",key("oku","VERB","CONV_IP",end="ADV")),came]))
    stand = ("durup",key("dur","VERB","CONV_IP",end="ADV"))
    sight = ("görünce",key("gör","VERB","CONV_INCA",end="ADV"))
    part = ("gördüğüm",key("gör","VERB","PART_DIK","POSS_1_SING",end="ADJ"))
    check("Yakın zincir",link([read,stand,comma,came],prior=3)=="z.1/1")
    check("Yakın zaman",link([read,sight,comma,came])=="z.1/1")
    check("İyelikli sıfat fiil",link([read,part,gate])=="z.1/1")
    check("Amaç sınırı",not link([read,came,("için",key("için","POSTP"))]))
    said = ("dedi",key("de","VERB","TAM_PAST","AGR_3_SING"))
    say = ("diye",key("diye","POSTP"))
    check("Solda aktarım",link([said,read,period],1)=="z.1/0")
    left = run([said,read,period],1)[1]
    check("Aktarımda iki yol",left["supported"]==[ken] and left["anchor_keys"]==[said[1]])
    spoke = ("söyledi",key("söyle","VERB","TAM_PAST","AGR_3_SING"))
    check("Başka aktarım fiili",link([spoke,read,period],1)=="z.1/0")
    check("Sıradan sol fiil",not link([came,read,period],1))
    check("Aktarımda grup sınırı",not link([said,read,period],1,cut=1))
    check("Aktarımda nokta",not link([said,period,read],2))
    check("Aktarımda karşıtlık",not link([said,("fakat",key("fakat","CONJ")),read],2))
    check("Aradaki bağımsız yargı",not link([said,came,comma,read],3))
    check("Alıntıda iç eylem",link([read,q,came,period,q,said])=="z.1/5")
    check("Açık alıntı",not link([read,q,came,period]))
    quote = [read,comma,q,came,period]
    ending = [q,say,said,period]
    here,full = run(quote,more=ending)
    check("İkinci cümle",not here["anchor"] and full["anchor"]=="z.2/2")
    check("Aktarım yok",not link(quote,more=[q,came,period]))
    check("Kapanış yok",not link(quote,more=[say,said,period]))
    check("Açılış yok",not link([read,period],more=ending))
    check("Alıntı kapalı",not link([read,q,came,period,q],more=ending))
    check("Belge sınırı",successor("3.174.99")=="3.174.100")
    check("Çekim gücü",govern(seq([came])[0])[0]>govern(seq([weak])[0])[0])
    check("İkinci kayıtta virgül",link(quote,more=[q,say,comma,said])=="z.2/3")
    return passed
