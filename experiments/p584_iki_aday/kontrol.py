"""Kullanıcı başlattığında P583 denetimlerini ve yapay karşıt örnekleri çalıştır."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p583_yer_zamiri_ve_koruma.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, evidence, resolve, decide, P3, ACC, DAT, P2


def tests():
    done = ["P583 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,end=None,root=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    def select(a,b,base=0,hold="",paths=None):
        first = dict(key="yeni",paths=[[2]] if paths is None else paths,score=a,reason="ilk")
        second = dict(key="eski",paths=[[1]],score=b,reason="ikinci")
        result = resolve([first,second],"eski",[[1]],base,hold)
        require(result==resolve([second,first],"eski",[[1]],base,hold),"Sıra bağımsızlığı")
        return result

    check("İki kol birlikte",select(2,0)["arms"]==list(ARMS))
    check("Tek ipucu",select(1,0)["arms"]==["genis"])
    check("Rakip de destekli",select(2,1,1)["arms"]==["genis"])
    check("Eşit güç",not select(2,2)["arms"])
    check("Hiç kanıt yok",not select(0,0)["arms"])
    check("İlk seçim güçlü",not select(1,2,2)["arms"])
    check("Üçüncü yol korunur",not select(2,0,2)["arms"])
    check("Kilitli",not select(2,0,hold="kilit")["arms"])
    check("Ortak fiziksel seçim",not select(2,0,paths=[[1]])["arms"])
    check("Boş fiziksel yol",not select(2,0,paths=[[]])["arms"])
    check("Birden çok fiziksel yol",not select(2,0,paths=[[2],[3]])["arms"])
    check("Eşleşen fiziksel yol",select(2,0)["ids"]==[2])

    det,adp,noun = w("bir","DET"),w("gibi","ADP"),w("taş","NOUN")
    def score(q,L=(),R=(),rival=None,before="",parallel=False):
        others = [q] if rival is None else [q,rival]
        return evidence(q,others,L,R,before,parallel)[0]

    check("Belirleyici ve ilgeç",score(noun,[det],[adp])==2)
    check("Tek başına belirleyici",not score(noun,[det]))
    check("Tek başına ilgeç",not score(noun,[],[adp]))
    check("Sıfatı ada dönüştürme",not score(w("sert","ADJ"),[det],[adp]))
    neg = w("gelmedi","VERB","POLARITY_NEG","TAM_PAST","AGR_3_SING")
    check("Korunan ayrılma",score(adp,R=[det,noun,neg],before="Bolu’dan ")==2)
    check("Düz kesme",score(adp,R=[det,noun,neg],before="Van'dan ")==2)
    check("Ayrılma yok",not score(adp,R=[det,noun,neg],before="Van "))
    check("Satır sınırı",not score(adp,R=[det,noun,neg],before="Van'dan\n"))
    prev = w("aldığın","VERB","PART_DIK",P2,end="ADJ")
    dat = w("kitabına","NOUN",P2,DAT)
    first = w("verdim","VERB","TAM_PAST","AGR_1_SING")
    check("Paralel yönelme",score(dat,[prev],[noun,first],parallel=True)==1)
    check("Paralellik yok",not score(dat,[prev],[noun,first]))
    acc = w("yolu","NOUN",ACC,root="yol")
    poss = w("yolu","NOUN",P3,root="yol")
    adv = w("hiç","ADV")
    neg1 = w("görmedim","VERB","POLARITY_NEG","TAM_PAST","AGR_1_SING")
    check("Nesne ve kişi",score(acc,[Word(",")],[adv,neg1],poss)==2)
    check("Kişi değişince",not score(acc,[Word(",")],[adv,neg],poss))
    check("Rakip yoksa",not score(acc,[Word(",")],[adv,neg1]))
    check("İyeliği kendiliğinden seçme",not score(poss,[Word(",")],[adv,neg1],acc))
    pair = dict(lock="",mode="erteleme",scores=[dict(key=q.key,paths=[[i]]) for i,q in enumerate((acc,poss),1)])
    check("Eski öneri sabit",decide(poss,dict(pair,mode="öneri"),pair["scores"],[],[],"",False)["mode"]=="koruma")
    check("İkileme kilidi",decide(poss,dict(pair,lock="ikileme"),pair["scores"],[],[],"",False)["hold"]=="ikileme")
    return done
