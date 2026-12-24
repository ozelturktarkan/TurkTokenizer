"""Başlatıcıya özel yapay karşıt bağlamlar ve kimlik kontrolleri."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p579_baglam_ve_koruma.kontrol import tests as earlier
from .hazirla import require
from .kural import ARMS, WIDE, Word, decision, quoted


def tests():
    done = ["P579 · "+v for v in earlier()]

    def check(label, condition):
        require(condition and label not in done,label)
        done.append(label)

    def w(raw,pos,*tags,end=None,root=None):
        k = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,k,(k,))

    def pick(t,q,L=(),R=(),before="",after="",paths=None):
        return decision(t,q,L,R,before,after,[[2]] if paths is None else paths,[[1]])

    def arms(*args,**kw):
        return tuple(pick(*args,**kw)["arms"])

    noun = w("Yazı","NOUN")
    other = w("Kısa","NOUN")
    adj = w("Kısa","ADJ")
    caption = (other,adj,[],[noun],"“"," Yazı”")
    check("Çift tırnakla ad",arms(*caption)==ARMS)
    check("Açılış eksik",not quoted(""," Yazı”",[noun]))
    check("Kapanış eksik",not quoted("“"," Yazı",[noun]))
    check("Uyumsuz tırnak",not quoted("“"," Yazı»",[noun]))
    check("Önceki satır",not quoted("“\n"," Yazı”",[noun]))
    check("Ayrı satır",not quoted("“","\nYazı”",[noun]))
    check("Ortak yol değişmez",not arms(*caption,paths=[[1]]))
    check("Aynı dizide destek kaydı",pick(*caption,paths=[[1]])["support"]==list(ARMS))
    check("İki fiziksel yol",not arms(*caption,paths=[[2],[3]]))
    check("Kodlanamayan yol",not arms(*caption,paths=[]))
    check("Bitişik tekrar",not arms(other,adj,[other],[noun],"“"," Yazı”"))
    check("Çift tek tırnak",quoted(" '' "," Yazı ''",[noun]))
    dat = w("eve","NOUN","CASE_DAT")
    part = w("olduğu","VERB","PART_DIK","POSS_3_SING",end="NOUN",root="ol")
    check("Yönelme ve ilgeç",arms(other,adj,[dat],[part,w("ile","ADP")])==ARMS)
    check("İlgeç olmadan geniş",arms(other,adj,[dat],[part])==WIDE)
    check("Yönelme olmadan",not arms(other,adj,[],[part]))
    adv = w("Kısa","ADV")
    finite = w("kalabilir","VERB","ABILITY","TAM_AOR","AGR_3_SING")
    check("Sıralı tarz",arms(other,adv,[w("ve","CONJ"),adj],[finite,Word(".")])==ARMS)
    check("Sıralama yok",not arms(other,adv,[],[finite]))
    aor = w("artar","VERB","TAM_AOR","AGR_3_SING")
    modifier = w("artar","VERB","PART_AOR",end="ADJ")
    aux = w("geldi","VERB","TAM_PAST","AGR_3_SING",root="gel")
    check("Durum değişimi",arms(aor,modifier,[noun],[dat,aux])==ARMS)
    check("Baş yetersiz",not arms(aor,modifier,[noun],[dat]))
    f = w("alacağım","VERB","PART_FUT","POSS_1_SING",end="NOUN")
    g = w("alacağım","VERB","PART_FUT","POSS_1_SING",end="ADJ")
    head = w("kitabın","NOUN","CASE_GEN")
    rec = pick(f,g,[],[head,w("en","ADV"),adj],paths=[[1]])
    check("Gelecek okuması ayrı",rec["same_ids"] and rec["support"]==list(ARMS) and not rec["arms"])
    check("Tek başına ad",not arms(f,g,[],[head]))
    check("İyelik ve zarf-fiil",pick(f,g,[],[w("evini","NOUN","POSS_3_SING","CASE_ACC"),
          w("gezerken","VERB","CONV_KEN",end="ADV")],paths=[[1]])["support"]==list(ARMS))
    check("Üstünlük ve zaman",arms(adv,adj,[w("en","ADV")],
          [noun,noun,w("ayında","NOUN","CASE_LOC"),finite])==ARMS)
    check("Üstünlükte yüklem eksik",not arms(adv,adj,[w("en","ADV")],
          [noun,noun,w("ayında","NOUN","CASE_LOC")]))
    clause = w("kaldığından","VERB","PART_DIK","POSS_3_SING","CASE_ABL",end="NOUN")
    check("Ad ve yan cümle",arms(adv,adj,[noun],[noun,clause,adv])==ARMS)
    check("Yan cümle tek destek",arms(adv,adj,[noun],[noun,clause])==WIDE)
    rival = w("Yeni","NOUN","POSS_3_SING",root="yen")
    new = w("Yeni","ADJ")
    next_group = [w("evler","NOUN","NUMBER_PL"),w("o","DET"),w("anki","ADJ","REL_KI_ADJ")]
    check("Yeni öbek",arms(rival,new,[],next_group)==ARMS)
    check("Cümle içi",not arms(rival,new,[noun],next_group,"önce "))
    check("Yeni öbek sınırı",not arms(adv,adj,[noun],[noun,Word(",")]))
    return done
