"""Kurmaca bağlam ve kimliklerle başlangıç kontrolleri."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p590_fiil_ve_token.olcum import reference_ids, matches, metrics
from experiments.p597_coklu_fiziksel_yol.kural import membership
from .hazirla import require, ARMS
from .kural import Word, decide, owner, score, pair, GEN, P2, P3, PP, PL, ACC
from .izler import views
from .olcum import interpretation


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)

    def key(pos,*tags,root="örnek",end=None):
        return pack([root,pos,[[tag,"-"] for tag in tags],end or pos])

    def word(pos,*tags,root="örnek",raw="örnek",end=None):
        k = key(pos,*tags,root=root,end=end)
        return Word(raw,k,(k,))

    second = key("NOUN",P2,ACC)
    third = key("NOUN",P3,ACC)
    other = key("NOUN",PL,P3,ACC)
    bare = key("NOUN")
    nominal = word("PROPN",GEN)
    plain = word("NOUN",GEN)
    pron = word("PRON",GEN,root="o")
    adj,det = word("ADJ"),word("DET")
    t = Word("örnek",second)
    paths = {second:[[1]],third:[[2]],bare:[[3]]}
    check("tamlayan yok",owner([],True)==("",""))
    check("kişi çifti",bool(pair(second,third)))
    check("ad çoğulu",not pair(second,other))
    check("dış hâl",not pair(second,key("NOUN",P3)))
    check("kök",not pair(second,key("NOUN",P3,ACC,root="başka")))
    check("iyelik yok",not pair(second,bare))
    for title,left,narrow,wide in (
            ("zamir",[pron],True,True),("özel ad",[nominal],False,True),
            ("cins ad",[plain],False,False),("sıfat",[adj,pron],False,True),
            ("iki niteleyici",[det,adj,pron],False,True),
            ("uzak",[det,adj,adj,pron],False,False),
            ("virgül",[Word(","),pron],False,False),
            ("kapalı",[Word("x"),pron],False,False),
            ("fiilimsi",[word("VERB","PART_AN",end="ADJ"),pron],False,False),
            ("çoğul ad",[word("NOUN",PL,GEN)],False,False),
            ("ikinci kişi",[word("PRON",GEN,root="sen")],False,False)):
        evidence,votes = decide(t,paths,left,[],"")
        check(title+" ters sıra",votes==decide(t,dict(reversed(list(paths.items()))),left,[],"")[1])
        check(title+" bütün adaylar",evidence.keys()==paths.keys())
        for arm,expect in zip(ARMS,(narrow,wide)):
            v = votes[arm]
            check(title+" "+arm,v["ids"]==([2] if expect else []))
            check(title+" kilit "+arm,not decide(t,paths,left,[],"koruma")[1][arm]["ids"])
    for title,options in (("ortak",{**paths,bare:[[2]]}),("boş",{**paths,third:[]}),
                          ("çoklu",{**paths,third:[[2],[4]]}),("eşit",{**paths,other:[[4]]})):
        check(title,not any(v["ids"] for v in decide(t,options,[pron],[],"")[1].values()))
    for winners,label in (([],"yetersiz"),([bare],"üçüncü"),([second],"mevcut"),
                          ([third],"kaynak"),([second,third],"eşit")):
        check("destek "+label,interpretation(winners,second,third)==label)
    for name,candidate,left,right in (
            ("ad",bare,[det],[]),("niteleme",key("ADJ"),[det],[word("NOUN")]),
            ("yan cümle",key("NOUN",PL,ACC),[adj],[word("VERB","PART_DIK",P3,end="NOUN")]),
            ("soru",key("VERB","TAM_FUT","AGR_3_SING"),[word("ADV",root="nasıl")],[]),
            ("zamir oku",key("PRON"),[],[Word(",")]),("ikileme",key("ADV"),[],[Word("örnek")])):
        check("kanıt "+name,score(t,candidate,left,right,True)[0]>0)
    check("tekil",reference_ids("DEV",third,paths,None)[0]==[2])
    check("çoklu DEV",reference_ids("DEV",third,{third:[[2],[3]]},None)[0] is None)
    check("web",reference_ids("P225",third,paths,[5])[0]==[5])
    check("sıra",membership([3,2],[[2,3]]) is False)
    check("küme",membership([3],[[2],[3]]) is True)
    check("kısmi",membership([2],[[2,3]]) is False)
    check("iki ölçüt",matches(third,[2],third,None)==(True,None))
    check("farklı dizi",matches(third,[2],third,[3])==(True,False))
    check("payda",metrics([dict(x_token=None,x_morph=True)],"x","örnek")["token_total"]==0)
    base = [dict(route="MORPH",start=0,end=1,ids=[1],chosen=second,keys=list(paths))]
    d = dict(start=0,end=1,lock="",key=second,ids=[1],representatives={third:[2]},
             decisions=decide(t,paths,[nominal],[],"")[1])
    v = views(base,{"0":d})
    check("taban",base[0]["ids"]==[1] and v["dar"]==v["p597"]==base)
    check("temsilci",v["genis"][0]["ids"]==[2] and v["genis"][0]["chosen"]==third)
    return passed
