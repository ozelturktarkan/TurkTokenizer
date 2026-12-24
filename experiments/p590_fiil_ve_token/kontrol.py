"""Yapay anahtar, dizi ve sayım denetimleri. Deney verisi okunmaz."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p589_dort_grup_baglam.kontrol import tests as previous
from .hazirla import require, ARMS
from .kural import noun_pair,owners,decide
from .olcum import matches,reference_ids,metrics


def tests():
    done = ["P589 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def key(chain,root="gel",pos="VERB",end="NOUN"):
        return pack([root,pos,chain,end])

    prefix = [["VOICE_CAUS","VERB"]]
    tail = [["POSS_3_PLUR","-"],["CASE_ACC","-"]]
    direct = prefix+[["PART_DIK","NOUN"]]
    zero = prefix+[["PART_DIK","ADJ"],["ZERO_NOUN","NOUN"]]
    a,b = key(direct+tail),key(zero+tail)
    base = key(direct+[["NUMBER_PL","-"]]+tail)
    different = key(zero+tail,root="git")
    check("Doğrudan ve sıfır ekli adlaşma",noun_pair(a,b) and noun_pair(b,a))
    check("Kök korunur",not noun_pair(a,different))
    check("Aynı anahtar bir çift değil",not noun_pair(a,a))
    check("Çatı korunur",not noun_pair(a,key(zero[1:]+tail)))
    check("İyelik olmadan",not noun_pair(key(direct),key(zero)))
    check("Adın sayısı korunur",not noun_pair(base,b))
    check("Kişi korunur",not noun_pair(a,key(zero+[["POSS_2_SING","-"],tail[1]])))
    check("Dış hâl korunur",not noun_pair(a,key(zero+tail[:1])))
    check("Son tür korunur",not noun_pair(a,key(zero+tail,end="ADJ")))
    check("Farklı sıfat-fiil",not noun_pair(a,key(prefix+[["PART_AN","ADJ"]]+zero[2:]+tail)))

    def opt(k,paths,l=0,w=0):
        return dict(key=k,paths=paths,local=l,wide=w,local_reason="yerel",wide_reason="ek")

    start = opt(base,[[1]])
    one = opt(a,[[2,3]],2,2)
    two = opt(b,[[2,3]])
    hint = opt(a,[[2,3]],0,1)
    def votes(x=one,y=two,extra=(),lock="",changed=False,ids=(1,)):
        trace = dict(scores=[start,x,y,*extra],key=base,lock=lock,
                     decisions={"genis":{"arms":["genis"] if changed else []}})
        result = decide(base,list(ids),trace)
        trace["scores"].reverse()
        require(result==decide(base,list(ids),trace),"P590 aday sırasına bağımlılık")
        return result

    def held(**kwargs):
        return not any(v["arms"] for v in votes(**kwargs).values())

    check("İki aday tek dizi",owners([one,two])=={(2,3):{a,b}})
    check("Güçlü destek iki kolda",all(v["arms"]==[k] and v["alt"]==a and v["ids"]==[2,3]
                                       for k,v in votes().items()))
    check("Ek ipucu yalnız genişte",not votes(hint)["dar"]["arms"] and votes(hint)["genis"]["arms"]==["genis"])
    check("Zayıf yerel destek",not votes(opt(a,[[2,3]],1,1))["dar"]["arms"])
    check("Sıfır ekli adayın bağımsız desteği",votes(opt(a,[[2,3]]),opt(b,[[2,3]],2,2))["dar"]["alt"]==b)
    check("Dizi eşleşmesi destek değildir",held(x=opt(a,[[2,3]])))
    check("İki aday da destekli",held(y=opt(b,[[2,3]],1,1)))
    check("Üçüncü rakip",held(extra=[opt(different,[[2,3]])]))
    check("Farklı köklü rakip",held(y=opt(different,[[2,3]])))
    check("Çoklu yol",held(x=opt(a,[[2,3],[4]],2,2)))
    check("Rakibin çoklu yolu",held(y=opt(b,[[2,3],[4]])))
    check("Boş yol",held(x=opt(a,[[]],2,2)))
    check("Eski dizi ile özdeş",held(ids=(2,3)))
    check("Diziler ayrık",held(y=opt(b,[[3,2]])))
    check("Önceki koruma",held(lock="sabit"))
    check("P589 seçimi sabit",held(changed=True))
    check("Her ikisi doğru",matches(a,[2,3],a,[2,3])==(True,True))
    check("Yalnız dizi doğru",matches(b,[2,3],a,[2,3])==(False,True))
    check("Yalnız çözümleme doğru",matches(a,[3,2],a,[2,3])==(True,False))
    check("İkisi de yanlış",matches(base,[1],a,[2,3])==(False,False))
    check("Dizi eksik",matches(a,[1],a,None)==(True,None))
    check("Tekil DEV",reference_ids("DEV",a,{a:[[2,3]]},None)[0]==[2,3])
    check("Çoklu DEV",reference_ids("DEV",a,{a:[[2,3],[4]]},None)[0] is None)
    check("Eksik DEV",reference_ids("DEV",a,{},None)[0] is None)
    check("Web kaynak kimliği",reference_ids("P225",a,{a:[[1]]},[2,3])[0]==[2,3])
    check("Web kimliği yok",reference_ids("P225",a,{a:[[1]]},None)[0] is None)
    data = [dict(test_morph=m,test_token=t) for m,t in
            ((True,True),(False,True),(True,False),(False,False),(True,None),(None,None))]
    z = metrics(data,"test","test")
    check("Paydalar bağımsız",(z["morph_ok"],z["morph_total"],z["token_ok"],z["token_total"])==(3,5,2,4))
    check("Dört sonuç ayrık",all(z[k]==1 for k in ("both","morph_only","token_only","neither")))
    return done
