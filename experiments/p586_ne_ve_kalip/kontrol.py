"""Kullanıcı başlattığında P585 denetimlerini ve yapay karşıt örnekleri çalıştır."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p585_esit_liderler.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, decide, cue


def tests():
    done = ["P585 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,end=None,root=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    det = w("Her","DET")
    adp = w("kadar","ADP")
    pron,noun,conj,adv = (w("ne",pos) for pos in ("PRON","NOUN","CONJ","ADV"))
    candidates = [dict(key=q.key,paths=[[i]]) for i,q in enumerate((pron,noun,conj,adv),1)]
    de = w("de","CONJ")
    cond = w("gelse","VERB","TAM_COND","AGR_3_SING")
    cop = w("gelmişse","VERB","TAM_EVID","COP_COND","AGR_3_SING")
    name = w("kitap","NOUN")
    verb = w("okur","VERB","TAM_AOR","AGR_3_SING")
    dat = w("ona","PRON","CASE_DAT")
    fused = w("nede","PRON","CASE_LOC",root="ne")
    mark = Word(",")
    right = [adp,name,cond,de]

    def vote(t=noun,old=pron,L=(det,),R=right,paths=candidates,hint=False):
        a = decide(t,old,paths,L,R,hint)
        require(a==decide(t,old,list(reversed(paths)),L,R,hint),"Aday sıra bağımsızlığı")
        return a

    check("Her ne kadar",vote()["arms"]==list(ARMS) and vote()["ids"]==[1])
    check("Ek fiil koşulu",vote(R=[adp,cop,de])["alt"]==pron.key)
    check("P584 zamiri yok",not vote(old=adv)["arms"])
    check("Zaten zamir",not vote(pron)["arms"])
    check("Her yok",not vote(L=[])["arms"])
    check("İlgeç yok",not vote(R=[cond,de])["arms"])
    check("Araya sözcük giriyor",not vote(R=[name]+right)["arms"])
    check("Koşul kanıtı yok",not vote(R=[adp,name,verb,de])["arms"])
    check("Bağlaç yok",not vote(R=[adp,cond])["arms"])
    check("Öbek sınırı",not vote(R=[adp,mark,cond,de])["arms"])
    check("Eksik aday",not vote(paths=candidates[1:])["arms"])
    check("Çoklu yol",not vote(paths=[dict(candidates[0],paths=[[1],[9]])]+candidates[1:])["arms"])
    check("Ortak kimlik",not vote(paths=[dict(candidates[0],paths=[[2]])]+candidates[1:])["arms"])
    check("Boş kimlik",not vote(paths=[dict(candidates[0],paths=[[]])]+candidates[1:])["arms"])
    pair = [name,verb,conj,de,name]
    check("Paralel bağlaç",vote(pron,L=[],R=pair)["arms"]==["baglam"] and vote(pron,L=[],R=pair)["ids"]==[3])
    check("İkinci ne sabit",not vote(conj,L=[],R=[de,name])["arms"])
    check("İkinci ne henüz zamir",not vote(pron,L=[],R=[name,verb,pron,de,name])["arms"])
    check("Eksik ortak baş",not vote(pron,L=[],R=pair[:-1])["arms"])
    check("Tekrar tek başına yetmez",not vote(pron,L=[],R=[name,name,conj,de,name])["arms"])
    check("İki ayrı cümle",not vote(pron,L=[],R=[name,verb,Word("."),conj,de,name])["arms"])
    case = [name,verb,dat,fused,dat,name,verb]
    check("Bitişik biçim ipucu",vote(pron,L=[],R=case)["alt"]==conj.key)
    check("Bitişik biçim ve tek yüklem",not vote(pron,L=[],R=case[:-1])["arms"])
    check("Yönelme eksik",not vote(pron,L=[],R=[name,verb,name]+case[3:])["arms"])
    adj = w("iyi","ADJ")
    past = w("yıllardı","NOUN","NUMBER_PL","COP_PAST","AGR_3_SING",end="VERB")
    they = w("onlar","PRON","NUMBER_PL")
    check("Derece zarfı",vote(pron,L=[],R=[adj,past,they])["alt"]==adv.key)
    check("BPE tek başına yetmez",not vote(pron,L=[],R=[Word("İyi"),past,they])["arms"])
    check("Kayıtlı sıfat ipucu",vote(pron,L=[],R=[Word("İyi"),past,they],hint=True)["ids"]==[4])
    check("Çoğul zamir eksik",not vote(pron,L=[],R=[adj,past])["arms"])
    check("Sıradan soru",not vote(pron,L=[],R=[name,verb,Word("?")])["arms"])
    return done
