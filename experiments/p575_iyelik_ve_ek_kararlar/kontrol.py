"""Çalıştırma sırasında yapay karşıt örnekler ve önceki kural denetimleri."""
from experiments.p574_yanlis_kabul.kontrol import tests as prior_tests
from .hazirla import require
from .kural import Cue,ARMS,decision
from experiments.p563_uc_sistem_dev_web.hazirla import pack

def tests():
    done=["P574 · "+x for x in prior_tests()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)
    def key(root,pos,*tags,end=None):
        return pack([root,pos,[[tag,"-"] for tag in tags],end or pos])
    def choose(a,b,left,right):
        return decision(a,b,[a,b],left,right)[0]
    def word(raw,root,pos,*tags,end=None):
        return Cue(raw,key(root,pos,*tags,end=end))
    adp,conj=key("ile","ADP"),key("ile","CONJ")
    l=word("başı","baş","NOUN","POSS_3_SING")
    r=word("sonu","son","NOUN","POSS_3_SING")
    loc=word("arasında","ara","NOUN","POSS_3_SING","CASE_LOC")
    abl=word("arasından","ara","NOUN","POSS_3_SING","CASE_ABL")
    n=word("yazma","yaz","VERB","VN_MA",end="NOUN")
    other=word("okuma","oku","VERB","VN_MA",end="NOUN")
    mod=word("hızlı","hızlı","ADJ")
    noun=word("bölüm","bölüm","NOUN")
    check("paralel iyelik",choose(adp,conj,[l],[r,loc])==ARMS)
    check("iyelikte aralık yok",not choose(adp,conj,[l],[r]))
    check("ortak ad yetmez",not choose(adp,conj,[noun],[mod,noun,loc]))
    check("eylem adı tekrarı",choose(adp,conj,[n],[mod,n,loc])==("baglam",))
    check("eylem adı ayrılma",not choose(adp,conj,[n],[mod,n,abl]))
    check("farklı kök",not choose(adp,conj,[n],[mod,other,loc]))
    check("öbek sınırı",not choose(adp,conj,[n],[Cue(","),n,loc]))
    check("eksik rakip",not decision(adp,conj,[adp],[l],[r,loc])[0])
    adj,adv=key("erken","ADJ"),key("erken","ADV")
    def part(root,*tags):
        return word("örnek",root,"VERB",*tags,"PART_DIK","POSS_3_SING","CASE_LOC",end="NOUN")
    check("zaman",choose(adj,adv,[],[part("dön")])==("baglam",))
    check("edilgen",not choose(adj,adv,[],[part("gör","VOICE_PASS")]))
    check("sıfat yüklemi",not choose(adj,adv,[],[part("ol")]))
    check("tamlayan",not choose(adj,adv,[word("onun","o","PRON","CASE_GEN")],[part("dön")]))
    check("sağ bağlam yok",not choose(adj,adv,[],[]))
    check("belirleyici",choose(key("bu","DET"),key("bu","PRON"),[],[Cue("ne"),noun])==ARMS)
    check("iyelik tabanı yeniden değiştirilmez",not choose(key("yol","NOUN","POSS_3_SING"),
            key("yol","NOUN","CASE_ACC"),[word("bir","bir","DET")],[part("aç")]))
    check("yönelme",choose(key("doktora","NOUN"),key("doktor","NOUN","CASE_DAT"),[],
            [word("ulaştık","ulaş","VERB","TAM_PAST","AGR_1_PLUR")])==ARMS)
    return done
