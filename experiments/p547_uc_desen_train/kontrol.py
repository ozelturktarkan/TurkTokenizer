"""Yalnız kullanıcı başlattığında çalışan küçük yapay sınamalar."""
from collections import Counter
import json
from experiments.p546_ortak_baglam.kontrol import checks as prior_checks
from .hazirla import require
from .bag import Word,path,decide,possible,compare,restrict,final
from .olcum import compare_keys,total,add
from .tani import parallel,repeated
from .tarama import choose


def checks():
    passed=["P546 · "+n for n in prior_checks()]
    require(len(passed)==54,"P546 sınama kaydı")
    def check(name,test):
        require(test and name not in passed,name)
        passed.append(name)
    def key(root,pos,seq=(),end=None):
        return json.dumps([root,pos,[s if isinstance(s,tuple) else (s,"-") for s in seq],end or pos],ensure_ascii=False)
    def w(raw,*keys):
        return Word(raw,tuple(path(k)for k in keys))
    a=key("gör","VERB",(("PART_DIK","NOUN"),"POSS_1_SING"),"NOUN")
    b=key("gör","VERB",(("PART_DIK","ADJ"),"POSS_1_SING"),"ADJ")
    noun=w("ada",key("ada","NOUN"))
    d=compare("gördüğüm",[],[noun],a,[a,b])
    check("Baş deseni",possible(a) and d["kind"]=="head" and d["proposal"]==b)
    check("Ters yön",compare("gördüğüm",[],[noun],b,[b,a])["proposal"]==b)
    check("Fiziksel değişim",final(d,{b:[[2]]},[1])["ids"]==[2])
    check("Aynı fiziksel dizi",final(d,{b:[[1]]},[1])["selected"]==b)
    check("Çoklu dizi",final(d,{b:[[1],[2]]},[1])["selected"]==a)
    check("Kodlanamayan rakip",final(d,{},[1])["reason"]=="physical_defer")
    check("Sınırda kapalı",compare("gördüğüm",[],[w(","),noun],a,[a,b])["reason"]=="insufficient")
    check("Sıra bağımsız",compare("gördüğüm",[],[noun],a,[b,a])==d)
    suffix=(("COP_GENERAL","VERB"),"AGR_3_SING")
    loc=key("karar","NOUN",("POSS_3_SING","CASE_LOC")+suffix,"VERB")
    qual=key("kararında","ADJ",suffix,"VERB")
    q=compare("kararındadır",[w("yönden"),w("her")],[],loc,[loc,qual])
    check("Değerlendirme",possible(loc) and q["kind"]=="quality" and q["proposal"]==qual)
    check("Yer okuması",compare("kararındadır",[],[],loc,[loc,qual])["proposal"]==loc)
    neg=("POLARITY_NEG",("PART_AN","ADJ"))
    verb=key("çek","VERB",(("VOICE_PASS","VERB"),)+neg,"ADJ")
    root=key("çekil","VERB",neg,"ADJ")
    person=w("oyuncu",key("oyuncu","NOUN"))
    dat=w("eve",key("ev","NOUN",("CASE_DAT",)))
    v=compare("çekilmeyen",[dat],[person],verb,[verb,root])
    check("Etkin kök",possible(verb) and v["kind"]=="voice" and v["proposal"]==root)
    check("Fail kanıtı",compare("çekilmeyen",[dat,w("tarafından")],[person],verb,[verb,root])["proposal"]==verb)
    x=key("yol","NOUN",("POSS_3_SING","CASE_ACC"))
    y=key("yol","NOUN",("POSS_2_SING","CASE_ACC"))
    p=decide("yolunu",[w("senin")],[],x,[x,y])
    check("Kişi kuralı yalnız tanı",p["proposal"]==y and restrict(p)["proposal"]==x)
    zero=key("genç","ADJ",(("ZERO_NOUN","NOUN"),"NUMBER_PL"),"NOUN")
    plain=key("genç","NOUN",("NUMBER_PL",))
    check("Diğer C dalı kapalı",not compare("gençler",[w("daha")],[],plain,[plain,zero])["kind"])
    conj=key("gerek","CONJ")
    pred=key("gerek","VERB",("TAM_AOR","AGR_3_SING"))
    finite=w("döndü",key("dön","VERB",("TAM_PAST","AGR_3_SING")))
    left,right=[dat,w("Gerek")],[dat,finite]
    check("Bağlaç yalnız tanı",compare("gerek",left,right,pred,[pred,conj])["proposal"]==pred)
    check("Çift hâl",repeated("gerek",left,right,"","").endswith("CASE_DAT"))
    check("Sağ hâl eksik",repeated("gerek",left,[noun,finite],"","").startswith("Sağ öbekte"))
    check("Yüklem eksik",repeated("gerek",left,[dat,noun],"","").startswith("Eş hâl var"))
    check("İç bağlaç",parallel([w("ancak"),noun,w("ve"),noun],"").startswith("İkinci bağlaç"))
    other=w("gittiklerini",key("git","VERB",(("PART_DIK","NOUN"),"POSS_3_PLUR","CASE_ACC"),"NOUN"))
    check("Koşut yapı",parallel([w(","),other,finite],"").startswith("Koşutluk bulundu"))
    check("Tek adayda model çağrılmaz",choose(None,("ev",),0,(plain,))==plain)
    check("Kayıp sayımı",compare_keys(a,b,a,"multiple")=="loss")
    check("Kazanç sayımı",compare_keys(a,b,b,"multiple")=="gain")
    check("Desteksiz kaynak",compare_keys(a,b,None,"unsupported")=="outside")
    check("Aday eksikliği",compare_keys(a,b,noun.raw,"root_gap")=="gap")
    check("Diğer rakip",compare_keys(a,b,plain,"multiple")=="other")
    c=Counter()
    for outcome in ("loss","kept","gain","gain","gap","outside"):
        add(c,outcome,outcome in ("loss","gain"))
    check("Kapsam ve fark",total(c)["present"]==4 and total(c)["after"]==3 and total(c)["before"]==2)
    check("Boş desen",total(Counter())["n"]==0)
    return passed
