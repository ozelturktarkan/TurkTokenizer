"""Yalnız kullanıcının başlattığı koşuda, bağımsız yapay birimlerle sözleşme denetimi."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p448_genis_zaman_ikileme.hazirla import canon
from .hazirla import require
from .bag import scan_document, FLAGS


def tests():
    rules=Rules()
    passed=[]
    def check(label,ok):
        require(ok,label)
        passed.append(label)
    def key(*tags,stem="x",root="VERB",end="NOUN"):
        return canon([stem,root,[[t,"-"] for t in tags],end])
    name=key("VN_MA")
    alternate=key("MAKE","VN_MA",root="NOUN",stem="y")
    imp=key("POLARITY_NEG","TAM_IMP","AGR_2_SING",end="VERB")
    plural=key("POLARITY_NEG","TAM_IMP","AGR_2_PLUR",end="VERB")
    positive=key("TAM_IMP","AGR_2_PLUR",end="VERB")
    neg=key("POLARITY_NEG","VN_MA","POSS_3_SING")
    poss=key("POSS_3_SING",root="NOUN")
    gen=key("CASE_GEN",root="NOUN")
    post=key(root="ADP",end="ADP")
    det=key(root="DET",end="DET")
    light=key("TAM_PROG1","AGR_3_SING",end="VERB",stem="yap")
    acc=key("CASE_ACC",stem="z",root="NOUN")
    noun=key(stem="z",root="NOUN")
    part=key("POLARITY_NEG","PART_DIK","POSS_3_SING","CASE_ACC",stem="z")
    ref=key("POLARITY_NEG","PART_AN",stem="z",end="ADJ")
    passive=key("VOICE_PASS","TAM_AOR","AGR_3_SING",end="VERB")
    def sent(*pools,order=1,doc="a",cut=None,gap=None,lack=None):
        units=[]
        text=""
        code=doc+str(order)
        for i,pool in enumerate(pools):
            if i:
                text+="\n" if i==gap else " "
            fixed=isinstance(pool,str)
            raw=pool if fixed else "örnek"
            units.append(dict(index=i,group=int(cut is not None and i>=cut),raw=raw,start=len(text),
                end=len(text)+len(raw),address=f"SYN/{code}/{i}",kind="PUNCTUATION" if raw in ".,!;?" else "WORD",
                keys=[] if fixed else sorted(pool),complete=i!=lack and not fixed))
            text+=raw
        return dict(code=code,text=text,order=order,doc=doc,units=units)
    def score(x,*context,i=0,m="joint"):
        result=next(scan_document(rules,[x,*context]))
        t=next((r for r in result["traces"] if r["index"]==i),None)
        return t["modes"][m] if t else None
    def role(*args,**kwargs):
        r=score(*args,**kwargs)
        return r["role"] if r else None
    pool=[name,alternate,imp]
    check("Dört dal",set(FLAGS)=={"K08.1","K08.2","K08.3","K08.4"})
    check("Nokta başlangıç varsayımı",role(sent(pool,"."),m="ending")=="K08.3")
    check("Nokta tek başına yetmez",role(sent(pool,"."))=="defer")
    check("Ertelemede tüm adaylar",score(sent(pool,"."))["kept"]==sorted(pool))
    check("Çoğul hitap",role(sent([plural],"."))=="K08.3")
    check("Çoğul yasak cümle içinde",role(sent([plural],[noun],"."))=="defer")
    check("Olumlu emir",role(sent([positive],".")) is None)
    check("Açık tekil uyarı",role(sent("Sakın",pool,"!"),i=1)=="K08.3")
    check("Uyarı sınırı",role(sent("Sakın",",",pool,"!"),i=2)=="defer")
    check("Ad tamlaması",role(sent(pool,[poss]))=="K08.2")
    check("İki ad yolu korunur",score(sent(pool,[poss]))["kept"]==sorted([name,alternate]))
    check("Yalın ad yetmez",role(sent(pool,[noun]))=="defer")
    check("Satır sonu",role(sent(pool,[poss],gap=1))=="defer")
    check("Grup sınırı",role(sent(pool,[poss],cut=1))=="defer")
    check("Eksik baş",role(sent(pool,[poss],lack=1))=="defer")
    check("Eksik hedef",role(sent(pool,[poss],lack=0)) is None)
    check("Destek fiili",role(sent([det],pool,[light]),i=1)=="object")
    check("Nesneye dal atanmaz",not score(sent([det],pool,[light]),i=1)["branches"])
    check("Nesnede eleme yok",score(sent([det],pool,[light]),i=1)["kept"]==sorted(pool))
    check("Olumsuz eylem adı",role(sent([gen],[neg],[post]),i=1)=="K08.4")
    check("İlgi eksik",role(sent([noun],[neg],[post]),i=1)=="defer")
    check("İlgeç eksik",role(sent([gen],[neg],[noun]),i=1)=="defer")
    check("Ayrı yollardan ek toplama yok",role(sent([gen],[name,imp],[post]),i=1)=="defer")
    check("Bozuk sıra",role(sent([gen],[key("VN_MA","POLARITY_NEG","POSS_3_SING")],[post]),i=1)=="defer")
    check("Bağımsız olumsuzluk",role(sent([part],[positive],"."),i=1) is None)
    x=sent([acc],pool,".")
    y=sent([noun],[name],".",order=2)
    check("Paralel görev",role(x,y,i=1)=="K08.1")
    check("Bağlam kapalı",role(x,y,i=1,m="local")=="defer")
    check("Kayıt atlama",role(x,sent([noun],[name],order=3),i=1)=="defer")
    check("Belge geçişi",role(x,sent([noun],[name],order=2,doc="b"),i=1)=="defer")
    check("Ortak ad eksik",role(x,sent([poss],[name],order=2),i=1)=="defer")
    x=sent([noun],[part],pool,".",order=4)
    y=sent([noun],[ref],[passive],".")
    check("Açıklama bağı",role(x,y,i=2)=="K08.1")
    check("Olumsuzluk hedefte değil",score(x,y,i=2)["links"][0]["evidence"]["index"]==1)
    check("Açıklama kapalı",role(x,y,i=2,m="parallel")=="defer")
    check("Başka kök",role(x,sent([noun],[ref],[key("VOICE_PASS","TAM_AOR","AGR_3_SING",end="VERB",stem="w")]),i=2)=="defer")
    check("Çelişen dayanak",role(x,y,sent([noun],[name],order=5),i=2)=="defer")
    check("Ayrı kontrol",rules.review(next(iter(rules.controls)),[name],FLAGS["K08.1"])["status"]=="control_only")
    return passed
