"""Kullanıcı başlattığında P582 denetimlerini ve yapay karşıt örnekleri çalıştır."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p582_esit_adaylar.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, decide, DAT, ABL, LOC, GEN, P3, P2, ACC


def tests():
    done = ["P582 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,end=None,root=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    def arms(t,q,L=(),R=()):
        return decide(t,q,L,R)["arms"]

    def loc(tag,L,R):
        return arms(w("şura","NOUN",tag),w("şura","PRON",tag),L,R)

    det = w("bu","DET")
    obj = w("paket","NOUN")
    gen = w("evin","NOUN",GEN)
    verb = w("döner","VERB","TAM_AOR","AGR_3_SING",root="dön")
    first = w("döneriz","VERB","TAM_AOR","AGR_1_PLUR",root="dön")
    ip = w("açılıp","VERB","CONV_IP",end="ADV")
    final = w("kalır","VERB","TAM_AOR","AGR_3_SING")
    end = Word(".")
    adv = w("hızla","ADV")
    check("Yön ve son yüklem",loc(DAT,[obj,det],[verb,end])==["baglam"])
    check("Yalnız hareket",not loc(DAT,[],[verb,end]))
    check("Birinci kişi",not loc(DAT,[obj,det],[first,end]))
    check("Eksik belirleyici",not loc(DAT,[obj],[verb]))
    check("Çıkış ve varış",not loc(DAT,[w("oradan","NOUN",ABL,root="ora"),det],[verb]))
    check("Bitmeyen yüklem",not loc(DAT,[obj,det],[verb,adv]))
    check("Tamlayan engeli",not loc(DAT,[gen,det],[verb]))
    check("Ettirgen engeli",not loc(DAT,[obj,det],[w("iletir","VERB","VOICE_CAUS","TAM_AOR","AGR_3_SING",root="git")]))
    check("Bulunma ve zarf-fiil",loc(LOC,[],[ip,gen,adv,final,end])==["baglam"])
    check("Tek yüklem",not loc(LOC,[],[final,end]))
    check("Ayrılma tek başına",not loc(ABL,[obj],[verb,end]))
    check("Eksik baş",not loc(LOC,[],[ip,obj,final]))
    check("Eksik yüklem",not loc(LOC,[],[ip,gen,adv]))
    check("İki bitimli fiil",not loc(LOC,[],[ip,gen,verb,final]))
    check("Virgül sınırı",not loc(LOC,[],[ip,gen,Word(","),final]))
    check("Bağlaç sınırı",not loc(LOC,[],[ip,gen,w("ve","CONJ"),final]))
    check("Çizgi sınırı",not loc(LOC,[],[ip,gen,Word("/"),final]))
    check("Başka zarf-fiil",not loc(LOC,[],[w("açarken","VERB","CONV_KEN",end="ADV"),gen,final]))
    aa,pp = w("yolu","NOUN",ACC,root="yol"),w("yolu","NOUN",P3,root="yol")
    plural = w("sokaklarda","NOUN","NUMBER_PL",LOC)
    conj = w("ve","CONJ")
    check("Sıralı tamlama",arms(aa,pp,[obj,Word(",")],[conj,plural])==list(ARMS))
    check("İlgeç tek başına",not arms(aa,pp,[obj],[w("ile","ADP"),obj]))
    check("Eksik sıra",not arms(aa,pp,[obj],[conj,plural]))
    part = w("açtığın","VERB","PART_DIK",P2,end="ADJ")
    a,b = w("evine","NOUN",P3,DAT),w("evine","NOUN",P2,DAT)
    check("İki yanda sınır",arms(a,b,[part,Word(",")],[Word(",")])==list(ARMS))
    check("Eksik sınır",not arms(a,b,[part],[Word(",")]))
    adj = w("açık","ADJ")
    aux = w("olmasın","VERB","POLARITY_NEG","TAM_IMP","AGR_3_SING",root="ol")
    check("Sıfat ve yardımcı fiil",not arms(adj,obj,[w("evden","NOUN",ABL)],[aux]))
    check("Belirleyici erteleme",not arms(adj,det,[part],[obj,verb]))
    fut = w("sığacak","VERB","TAM_FUT","AGR_3_SING")
    mod = w("sığacak","VERB","PART_FUT",end="ADJ")
    dat = w("eve","NOUN",DAT)
    check("Yüzey desteği",arms(fut,mod,[dat],[Word("genişlikte"),aux])==list(ARMS))
    check("Yüzey tek başına",not arms(fut,mod,[dat],[Word("genişlikte")]))
    check("İlgisiz yüzey",not arms(fut,mod,[dat],[Word("evde"),aux]))
    check("Boş bağlam",not arms(fut,mod))
    return done
