"""Her dal için ayrı olumlu, karşıt ve sınır denetimleri. Kullanıcı koşusu çağırır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect
from .hazirla import require


def tests():
    rules, passed = Rules(), []
    def check(name, ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root, *tags, kind="NOUN", end="NOUN"):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end],ensure_ascii=False)
    def verb(root,*tags):
        return key(root,*tags,kind="VERB",end="VERB")
    def probe(words,i=0,cut=None):
        units, start = [], 0
        for j,(word,keys) in enumerate(words):
            units.append(dict(address=f"probe/{j}",raw=word,word=word not in (",",".","!","?"),
                              keys=keys,complete=True,start=start,end=start+len(word),
                              group=int(cut is not None and j>=cut)))
            start += len(word)+1
        return inspect(units,i,rules)
    def role(*args, **kw):
        return (probe(*args,**kw)["relation"] or {}).get("branch")

    acc = key("kaydet","CASE_ACC")
    label = ("Kaydet’i",[acc,key("kaydet","POSS_3_SING")])
    click = ("tıklatın",[verb("tıkla","VOICE_CAUS","TAM_IMP","AGR_2_PLUR")])
    end = (".",[])
    q = probe([label,click,end])
    check("K07.1 · etiket",q["relation"] and q["relation"]["branch"]=="K07.1")
    check("K07.1 · sınır",q["relation"]["span"]==[0,6] and q["relation"]["anchor"]=="probe/1")
    check("K07.1 · belirtme",q["supported"]==[acc] and not q["applied"])
    check("K07.1 · tıklanmayan nesne",role([label,("okudum",[verb("oku","TAM_PAST","AGR_1_SING")])]) is None)
    check("K07.1 · kesmesiz",role([("kaydet",[acc]),click]) is None)
    check("K07.1 · sınır geçilmez",role([label,click],cut=1) is None)
    check("K07.1 · aday yok",probe([("Kaydet'i",[]),click])["status"]=="no_candidates")
    first = ("Ağ",[key("ağ")])
    loc = key("izleyici","POSS_3_SING","CASE_LOC")
    env = ("İzleyicisi’nde",[loc,key("izleyici","CASE_ACC")])
    exists = ("vardır",[key("var","COP_GENERAL","AGR_3_SING",end="VERB")])
    q = probe([first,env,(",",[]),exists],1)
    check("K07.2 · araçta bulunma",q["relation"] and q["relation"]["branch"]=="K07.2")
    check("K07.2 · bulunma yolu",q["supported"]==[loc])
    check("K07.2 · aralık",q["relation"]["span"]==[0,len("Ağ İzleyicisi")])
    check("K07.2 · fiziksel yer",role([first,("Binası’nda",[loc]),exists],1) is None)
    check("K07.2 · bağ yok",role([first,env,end],1) is None)
    check("K07.2 · nokta",role([first,env,end,exists],1) is None)
    check("K07.2 · aday eksik",probe([first,(env[0],[]),exists],1)["status"]=="no_candidates")
    gen = key("izleyici","POSS_3_SING","CASE_GEN")
    owner = ("İzleyicisi'nin",[gen,loc])
    action = ("çalışmasını",[key("çalış","VN_MA","POSS_3_SING","CASE_ACC",kind="VERB")])
    q = probe([first,owner,action],1)
    check("K07.3 · araçtan fiilimsiye",q["relation"] and q["relation"]["branch"]=="K07.3")
    check("K07.3 · ilgi",q["supported"]==[gen] and q["relation"]["anchor"]=="probe/2")
    check("K07.3 · eksiz ad",role([first,owner,first],1) is None)
    check("K07.3 · rakip kişi",role([first,owner,("geldiğin",[key("gel","PART_DIK","POSS_2_SING")])],1) is None)
    check("K07.3 · sözcükler arası aktarım",role([first,owner,("ad",[key("a","VN_MA"),key("b","POSS_3_SING")])],1) is None)
    check("K07.3 · ilişki var yol yok",probe([first,(owner[0],[loc]),action],1)["status"]=="missing_reading")
    check("K07.3 · bağlaç",role([first,owner,("ve",[]),action],1) is None)
    cmd = verb("aç","TAM_IMP","AGR_2_PLUR")
    direct = ("Açın",[cmd,key("aç","CASE_GEN")])
    q = probe([label,direct,end],1)
    check("K07.4 · yönerge",q["relation"] and q["relation"]["branch"]=="K07.4")
    check("K07.4 · çift yön",q["relation"]["anchor"]=="probe/0" and q["supported"]==[cmd])
    check("K07.4 · küçük harf",role([label,("açın",[cmd]),end],1)=="K07.4")
    check("K07.4 · nesnede aday eksik",role([("Kaydet’i",[]),direct,end],1)=="K07.4")
    check("K07.4 · soruda emir yok",role([label,direct,("?",[])],1) is None)
    check("K07.4 · tekil emir ayrı",role([label,("aç",[verb("aç","TAM_IMP","AGR_2_SING")])],1) is None)
    check("K07.4 · emir tek başına",role([direct,end]) is None)
    check("K07.4 · olumsuzluk",role([label,("açmayın",[verb("aç","POLARITY_NEG","TAM_IMP","AGR_2_PLUR")])],1) is None)
    return passed
