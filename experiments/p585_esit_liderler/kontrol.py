"""Kullanıcı başlattığında P584 denetimlerini ve yapay karşıt örnekleri çalıştır."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p584_iki_aday.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, support, resolve, decide, P3, ACC, DAT, P2, GEN, PASS, PL, CAUS


def tests():
    done = ["P584 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,end=None,root=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    def vote(i,n,paths=None):
        return dict(key=str(i),score=n,reason="ipucu",paths=[[i]] if paths is None else paths)

    def choose(scores,base=0,hold=""):
        out = resolve(scores,"1",[[1]],base,hold)
        for order in (scores[::-1],scores[1:]+scores[:1]):
            require(out==resolve(order,"1",[[1]],base,hold),"Aday sırası")
        return out

    a,b,c = vote(1,0),vote(2,2),vote(3,0)
    check("İki lider",choose([a,b])["arms"]==list(ARMS))
    check("Üç lider",choose([a,b,c])["ids"]==[2])
    check("28 lider",choose([a,b]+[vote(i,0) for i in range(3,29)])["arms"]==list(ARMS))
    check("Aynı destek",not choose([a,b,vote(3,2)])["arms"])
    check("Destek yok",not choose([a,c])["arms"])
    check("Zayıf destek",choose([a,c,vote(4,1)])["arms"]==["genis"])
    check("İkinci destek",choose([a,b,vote(3,1)])["arms"]==["genis"])
    check("Liderlerin dışında güçlü taban",not choose([b,c],2)["arms"])
    check("Daha zayıf taban",choose([b,c],1)["arms"]==["genis"])
    check("Eski seçim kilidi",not choose([a,b],hold="kilit")["arms"])
    check("Ortak fiziksel dizi",not choose([a,vote(2,2,[[1]])])["arms"])
    check("Çoklu fiziksel yol",not choose([a,vote(2,2,[[2],[3]])])["arms"])
    check("Boş yol",not choose([a,vote(2,2,[[]])])["arms"])
    check("Diğer liderle ortak yeni yol",choose([a,b,vote(3,0,[[2]])])["arms"]==["genis"])
    check("Taban lider",not choose([vote(1,2),c],2)["arms"])

    def score(q,L=(),R=(),rival=None):
        return support(q,[q,rival] if rival else [q],L,R)[0]

    adj = w("açık","ADJ")
    noun = w("kitap","NOUN")
    gen = w("evin","NOUN",GEN)
    adv = w("neden","ADV")
    conj = w("ama","CONJ")
    obj = w("okumayı","VERB","VN_MA",ACC,end="NOUN")
    part = w("sevdiği","VERB","PART_DIK",P3,end="ADJ")
    check("Soru zarfı",score(adv,[gen],[noun,obj,part])==2)
    check("Tamlayan yok",not score(adv,[],[noun,obj,part]))
    check("Yan yüklem yok",not score(adv,[gen],[noun,obj]))
    check("Çekimli ad yerine eylem adı gerekli",not score(adv,[gen],[noun,noun,part]))
    imp = w("yazılsın","VERB",PASS,"TAM_IMP","AGR_3_SING",root="yaz")
    cond = w("yazılırsa","VERB",PASS,"TAM_AOR","COP_COND","AGR_3_SING",root="yaz")
    wrong = w("okunursa","VERB",PASS,"TAM_AOR","COP_COND","AGR_3_SING",root="oku")
    check("Ortak çatı ve kök",score(imp,[cond],[gen])==2)
    check("Farklı kök",not score(imp,[wrong],[gen]))
    check("Tamlayan başlatmıyor",not score(imp,[cond],[noun]))
    q = w("çalışacaklar","VERB","TAM_FUT","AGR_3_PLUR",root="çalış")
    z = w("çalışacaklar","VERB",CAUS,"TAM_FUT","AGR_3_PLUR",root="çal")
    acc = w("evini","NOUN",P3,ACC)
    check("Ettirgen rakip",score(q,[acc,gen],[Word(".")],z)==2)
    check("Ettirgen rakip yok",not score(q,[acc,gen],[Word(".")]))
    check("Eksik tamlayan",not score(q,[acc],[],z))
    check("Eksiz ad desteği",score(noun,[w("bir","DET")],[w("için","ADP")])==2)
    check("Yönelme eki",not score(w("eve","NOUN",DAT),[w("bir","DET")],[w("için","ADP")]))
    pos = w("evin","NOUN",P2)
    wish = w("olsun","VERB","TAM_IMP","AGR_3_SING",root="ol")
    check("Yüklem desteği",score(pos,[conj],[adj,wish])==2)
    check("Yüklem yok",not score(pos,[conj],[adj]))
    check("İlgi eki",not score(gen,[conj],[adj,wish]))
    tie = dict(lock="",mode="erteleme",scores=[dict(key=x.key,paths=[[i]]) for i,x in enumerate((gen,pos),1)])
    prior = dict(arms=["genis"],hold="",base_score=0)
    check("P584 ek kazanım kilidi",decide(pos,tie,tie["scores"],[],[],prior)["mode"]=="koruma")
    check("P584 eski taban desteği",decide(gen,tie,tie["scores"],[],[],dict(prior,arms=[],base_score=2))["mode"]=="koruma")
    check("Önceki ikileme kilidi",decide(gen,dict(tie,lock="ikileme"),tie["scores"],[],[],None)["hold"]=="ikileme")
    return done
