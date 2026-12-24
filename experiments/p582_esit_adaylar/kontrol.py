"""Kullanıcı başlattığında P581 sınamaları ve yapay karşıt bağlamlar."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p581_yuklem_ve_kosul.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, support, resolve, P3, ACC, DAT, GEN


def tests():
    done = ["P581 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,root=None,end=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    def entry(k,score,paths):
        return dict(key=k,score=score,paths=paths,reason="örnek")

    def pick(*items,stable=True):
        return resolve(items,"a",[[1],[4]],stable)

    first,weak = entry("b",2,[[2]]),entry("c",1,[[3]])
    tied = entry("d",2,[[5]])
    check("Tek güçlü",pick(first)["arms"]==list(ARMS))
    check("Zayıf geniş",pick(weak)["arms"]==["genis"])
    check("Zayıf rakip",pick(first,weak)["arms"]==["genis"])
    check("Sıra değişmez",pick(weak,first)==pick(first,weak))
    check("Eşit ek kanıt",not pick(first,tied)["arms"])
    check("Sırasız eşitlik",pick(first,tied)==pick(tied,first))
    check("Kanıtsız",not pick(entry("b",0,[[2]]))["arms"])
    check("Daha önce değişmiş sıralama",not pick(first,stable=False)["arms"])
    check("Çok yollu",not pick(entry("b",2,[[2],[3]]))["arms"])
    check("Ortak dizi",not pick(entry("b",2,[[1]]))["arms"])
    check("Başka taban yolu",not pick(entry("b",2,[[4]]))["arms"])
    check("Kodlama yok",not pick(entry("b",2,[]))["arms"])
    check("Taban",not pick(entry("a",2,[[1]]))["arms"])
    check("Belirsiz lider geriye düşmez",not pick(entry("b",2,[[4]]),weak)["arms"])
    check("İkileme koruması",not resolve([first],"a",[[1]],True,"bitişik ikileme ayrı kontrol")["arms"])
    check("Eski seçim koruması",not resolve([first],"a",[[1]],True,"önceki ek seçim sabit")["arms"])

    def vote(t,q,L=(),R=()):
        return support(t,q,L,R)[0]

    base = w("yazarım","VERB","TAM_AOR","AGR_1_SING",root="yaz")
    noun = w("yazarım","NOUN","POSS_1_SING",root="yazar")
    my = w("benim","PRON",GEN,root="ben")
    dat = w("eve","NOUN",DAT)
    fin = w("döndü","VERB","TAM_PAST","AGR_3_SING")
    check("Açık kişi",vote(base,noun,[my],[dat,fin])==2)
    check("Tek kişi ipucu",vote(base,noun,[my])==1)
    check("Kişi uyuşmazlığı",vote(base,noun,[w("senin","PRON",GEN,root="sen")],[dat,fin])==0)
    check("Aynı çözümleme",vote(base,base)==0)
    adj = w("uzun","ADJ")
    adv = w("uzun","ADV")
    conj = w("ve","CONJ")
    ability = w("sürebilir","VERB","ABILITY","TAM_AOR","AGR_3_SING")
    check("İki tarz zarfı",vote(adj,adv,[],[conj,adv,ability])==2)
    check("Yeterlik yok",vote(adj,adv,[],[conj,adv,fin])==0)
    check("Sayı adı",vote(adj,adv,[],[Word("3"),w("bin","NUM")])==2)
    check("Tek rakam",vote(adj,adv,[],[Word("3")])==0)
    n = w("evi","NOUN",P3,root="ev")
    obj = w("evi","NOUN",ACC,root="ev")
    conv = w("alıp","VERB","CONV_IP",end="ADV")
    check("Sıralı nesne",vote(n,obj,[conj],[dat,conv])==2)
    check("Yönelme yok",vote(n,obj,[conj],[noun,conv])==0)
    check("Edilgen",not vote(n,obj,[conj],[dat,w("alınıp","VERB","VOICE_PASS","CONV_IP",end="ADV")]))
    check("Sayı ve yönelme",vote(n,obj,[w("iki","NUM")],[w("bir","DET"),dat,fin])==2)
    future = w("bakacak","VERB","TAM_FUT","AGR_3_SING",root="bak")
    mod = w("bakacak","VERB","PART_FUT",root="bak",end="ADJ")
    aux = w("olursa","VERB","TAM_AOR","COP_COND","AGR_3_SING",root="ol")
    check("Koşullu yardımcı",vote(future,mod,[],[aux])==2)
    check("Başka yüklem",vote(future,mod,[],[fin])==0)
    check("Geçişsiz bağlam",not vote(future,mod))
    check("Çatı farkı",not vote(future,w("bakılacak","VERB","VOICE_PASS","PART_FUT",root="bak",end="ADJ"),[],[aux]))
    check("Boş komşu",not vote(adj,adv,[Word()],[Word()]))
    return done
