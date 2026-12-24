"""Başlatıcıdaki sentetik kontroller, hedef kayıt veya etiket kullanmaz."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p578_tum_adaylar.kontrol import tests as earlier
from .hazirla import require
from .kural import decide, question, Word, ARMS


def tests():
    done = ["P578 · "+v for v in earlier()]

    def check(name, ok):
        require(ok and name not in done,name)
        done.append(name)

    def key(pos,*tags):
        return pack(["örnek",pos,[[t,"-"] for t in tags],pos])

    def w(pos,*tags):
        k = key(pos,*tags)
        return Word("örnek",k,(k,))

    def arms(p,q,L=(),R=(),before="",after=""):
        return tuple(decide(p,q,L,R,before,after)["arms"])

    cond = key("ADJ","COP_COND","AGR_3_SING")
    conj = key("CONJ")
    check("İki soru odağı",arms(cond,conj,before="Yaz mı ",after=" kış mı?")==("soru",))
    check("Paralel öbek",arms(cond,conj,before="Bu mu aynı gün geldi, ",
          after=" öbürü mü aynı gün gelecek?")==ARMS)
    check("Soru eksik",not arms(cond,conj,before="Bütün ",after=" daha iyi mi?"))
    check("Cümle sınırı",not question("İyi mi? Sonra ", " kötü mü?")[0])
    check("İki taraflı soru tek ortak sözcük",question("Gül mü bugün açtı, ", " dal mı bugün koptu?")== (True,()))
    check("Satır sonu",not question("Ev mi\n", " okul mu?")[0])
    check("Büyük harf uyumu",question("O MU İLK GÜN ", " bu mu ilk gün?")[1] == ("ilk","gün"))
    prep = key("ADP")
    count = w("NUM","CASE_ABL")
    temporal = w("VERB","VN_MA","CASE_ABL")
    check("Miktar",not arms(key("ADJ"),prep,[count]))
    check("Zaman",arms(key("ADV"),prep,[temporal])==ARMS)
    check("Tek başına ayrılma",not arms(key("ADV"),prep,[w("NOUN","CASE_ABL")]))
    check("Olumsuz zarf-fiil",arms(key("ADV"),prep,[w("VERB","CONV_MADAN")])==ARMS)
    p3,p2 = (key("NOUN",tag,"CASE_DAT") for tag in ("POSS_3_SING","POSS_2_SING"))
    cmd = w("VERB","TAM_IMP","AGR_2_SING")
    final = [cmd,Word("!")]
    conditional = w("VERB","TAM_COND","AGR_3_SING")
    check("Koşul ve doğrudan emir",arms(p3,p2,[conditional],final)==ARMS)
    check("Koşul yüzeyi",arms(p3,p2,[Word("geliyorsa")],final)==ARMS)
    check("Emir yalnız",not arms(p3,p2,[],final))
    check("Komşu emir",not arms(p3,p2,[cmd],final))
    check("Aktarımlı emir",not arms(p3,p2,[conditional],[cmd,w("VERB","TAM_AOR","AGR_1_SING")]))
    gen = w("PRON","CASE_GEN")
    check("Çift tamlayan",not arms(p3,p2,[gen,gen],final))
    finite = w("VERB","TAM_PAST","AGR_3_SING")
    obj = w("NOUN","CASE_ACC")
    check("Eksik zamir kanıtı",not arms(key("DET"),key("PRON"),[],[finite]))
    check("Nesne ve sınır",arms(key("DET"),key("PRON"),[obj],[finite,Word(".")])==ARMS)
    check("Koşul ve ad belirsizliği",not arms(key("DET"),key("PRON"),[obj],[conditional,Word(".")]))
    check("Bağımsız öneri",arms(key("ADP"),key("ADJ"))==ARMS)
    return done
