"""Yalnız kurmaca adaylar ve kimliklerle başlangıç denetimleri."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p590_fiil_ve_token.olcum import reference_ids,matches,metrics
from .hazirla import ARMS,require
from .kural import Word,decide,membership,rival
from .izler import preference,views


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)

    def key(pos,*tags,root="örnek",end=None):
        return pack([root,pos,[[tag,"-"] for tag in tags],end or pos])

    def word(pos,*tags,raw="örnek",end=None):
        k = key(pos,*tags,end=end)
        return Word(raw,k,(k,))

    det,pron,adj,proper = (key(tag) for tag in ("DET","PRON","ADJ","PROPN"))
    t = Word("örnek",det)
    title = Word("Örnek",adj)
    paths = {det:[[1]],pron:[[2],[3]],adj:[[4]],proper:[[5],[6],[7]]}
    verb = word("VERB","TAM_PAST","AGR_3_SING")
    noun = word("NOUN")
    marked = word("NOUN","CASE_ACC")
    dat = word("NOUN","CASE_DAT")
    time = word("VERB","PART_DIK","POSS_3_SING","CASE_LOC",end="NOUN")
    name = word("PROPN",raw="Deneme")
    mod = word("VERB","PART_AN",end="ADJ")
    cap = word("NOUN","POSS_3_SING",raw="Bölümü")
    checks = [
        ("doğrudan yüklem",t,[],[verb],2),
        ("üçüncü çoğul",t,[],[word("VERB","TAM_PAST","AGR_3_PLUR")],0),
        ("kişi yok",t,[],[word("VERB","TAM_PAST")],0),
        ("zaman yok",t,[],[word("VERB","AGR_3_SING")],0),
        ("yerleşik ad",t,[],[noun,verb],0),
        ("zaman öbeği",t,[word("CONJ")],[time],1),
        ("öbek içi",t,[noun],[time],0),
        ("belirtme ve yönelme",t,[Word(",")],[marked,dat,verb],1),
        ("yönelme yok",t,[],[marked,noun,verb],0),
        ("belirtme yok",t,[],[noun,dat,verb],0),
        ("nokta sınırı",t,[],[Word("."),verb],0),
        ("boş",t,[],[],0),
        ("iki özel ad",title,[name],[name],2),
        ("baş harf",title,[],[noun],0),
        ("niceleme",title,[],[word("PRON")],0),
        ("terim",title,[mod],[noun,cap],1),
        ("sıfat-fiil yok",title,[noun],[noun,cap],0),
        ("küçük harf",Word("örnek",adj),[name],[name],0),
    ]
    for label,target,left,right,grade in checks:
        v = decide(target,paths,left,right,"")
        check(label+" düzey",v["level"]==grade)
        check(label+" kollar",v["arms"]==[k for k in ARMS if grade>=(2 if k=="dar" else 1)])
        check(label+" kilit",not decide(target,paths,left,right,"önceki karar")["arms"])
        reverse = {k:list(reversed(paths[k])) for k in reversed(paths)}
        check(label+" sıra",v==decide(target,reverse,left,right,""))
    for idx,options in enumerate(([],[[2]],[[2],[2]],[[],[2]])):
        check(f"çokluk {idx}",not rival(t,{det:[[1]],pron:options}))
    for idx,wrong in enumerate((key("PRON",root="öteki"),key("PRON","CASE_ACC"),key("PRON",end="ADJ"))):
        check(f"rakip {idx}",not rival(t,{det:[[1]],wrong:[[2],[3]]}))
    check("seçim yok",not rival(Word(),paths))
    check("yol yok",not rival(t,{}))
    check("çoklu DEV",reference_ids("DEV",pron,paths,None)[0] is None)
    check("tekil DEV",reference_ids("DEV",det,paths,None)[0]==[1])
    check("açık web referansı",reference_ids("P225",pron,paths,[3])[0]==[3])
    check("etiketsiz dizi",matches(pron,[2],pron,None)==(True,None))
    check("kısmi dizi",membership([2],[[2,3]]) is False)
    check("sıralı dizi",membership([3,2],[[2,3]]) is False)
    check("ikinci dizi",membership([3],paths[pron]) is True)
    check("referanssız",membership([3],[]) is None)
    check("sözlük sırası",preference([{"a":1,"b":2}])==preference([{"b":2,"a":1}]))
    check("iki ayrı payda",metrics([dict(x_token=None,x_morph=True)],"x","örnek")["token_total"]==0)
    base = [dict(route="MORPH",start=0,end=1,ids=[1],chosen=det,keys=list(paths))]
    d = dict(start=0,end=1,lock="",key=det,ids=[1],representatives={pron:[3]},
             **decide(t,paths,[],[time],""))
    v = views(base,{"0":d})
    check("taban",base[0]["ids"]==[1] and v["dar"]==v["p596"]==base)
    check("temsilci",v["genis"][0]["ids"]==[3] and v["genis"][0]["chosen"]==pron)
    return passed
