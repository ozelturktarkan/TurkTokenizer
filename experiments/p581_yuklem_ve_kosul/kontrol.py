"""Kullanıcı başlattığında P580 denetimlerini ve yapay karşıt örnekleri çalıştır."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p580_zayif_kanit.kontrol import tests as previous
from .hazirla import require
from .kural import ARMS, Word, decide


def tests():
    done = ["P580 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,end=None,root=None):
        key = pack([root or raw,pos,[[x,"-"] for x in tags],end or pos])
        return Word(raw,key,(key,))

    base = w("okur","VERB","TAM_AOR","AGR_3_SING",root="oku")
    part = w("okur","VERB","PART_AOR",end="ADJ",root="oku")
    obj = w("kitap","NOUN")
    dat = w("duruma","NOUN","CASE_DAT")
    cond = w("gelmişse","VERB","TAM_EVID","COP_COND","AGR_3_SING",root="gel")
    cond2 = w("gelse","VERB","TAM_COND","AGR_3_SING",root="gel")
    plain = w("geldi","VERB","TAM_PAST","AGR_3_SING",root="gel")
    final = w("seviniriz","VERB","TAM_AOR","AGR_1_PLUR",root="sevin")
    vn = w("okuması","VERB","VN_MA","POSS_3_SING",end="NOUN")
    end = Word(".")
    def result(tail,aux=cond,head=dat,left=(obj,),q=part,t=base,narrow=True,complete=True):
        return decide(t,q,left,[head,aux,*tail],narrow,complete)
    def arms(*args,**kw):
        return result(*args,**kw)["arms"]

    check("Koşul ve başka yüklem",arms([final,end])==["kosul"])
    check("Yüklem kaydı",result([vn,final,end])["predicate_key"]==final.key)
    check("Birincil koşul",arms([final],aux=cond2)==["kosul"])
    check("Ünlemle kapanış",arms([final,Word("!")])==["kosul"])
    check("Tek koşul",not arms([end]))
    check("Boş kuyruk",not arms([]))
    check("Koşulsuz son",not arms([end],aux=plain))
    check("Koşulsuz iki fiil",not arms([final],aux=plain))
    check("Koşulsuz fiil bilgisi",not result([end],aux=plain)["conditional"])
    check("Son yüklem de koşullu",not arms([cond2,end]))
    check("Eylem adı yüklem olamaz",not arms([vn,end]))
    check("Sıfat-fiil yüklem olamaz",not arms([part,end]))
    check("Arada bitimli fiil",not arms([plain,final]))
    check("Nokta sınırı",not arms([end,final]))
    check("Bağlaç sınırı",not arms([w("ve","CONJ"),final]))
    check("Belirsiz birim",not arms([Word("x"),final]))
    check("Pencere kesintisi",not arms([final],complete=False))
    check("Sonda ad",not arms([final,obj]))
    check("Sol ad yok",not arms([final],left=[]))
    check("Yalın baş",not arms([final],head=obj))
    check("Farklı yardımcı",not arms([final],aux=w("kalsa","VERB","TAM_COND","AGR_3_SING",root="kal")))
    check("Farklı kök",not arms([final],q=w("gezer","VERB","PART_AOR",end="ADJ",root="gez")))
    derived = w("okutur","VERB","VOICE_CAUS","TAM_AOR","AGR_3_SING",root="oku")
    other = w("okutur","VERB","VOICE_CAUS","PART_AOR",end="ADJ",root="oku")
    check("Türetim korunur",arms([final],t=derived,q=other)==["kosul"])
    check("Türetim farklı",not arms([final],t=derived))
    check("Geniş tek başına",not arms([final],narrow=False))
    noun = w("açık","NOUN")
    adj = w("açık","ADJ")
    check("Diğer dar öneri",arms([],t=noun,q=adj)==list(ARMS))
    check("Yalnız geniş niteleme",not arms([],t=noun,q=adj,narrow=False))
    check("Kontrol kaydı",result([],t=noun,q=adj,narrow=False)["family"]=="kontrol")
    return done
