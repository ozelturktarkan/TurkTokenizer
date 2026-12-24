"""BASLAT.cmd içinde çalışan, dil verisinden ayrı sözleşme sınamaları."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p418_tamlayan_tamlanan.bag import Word
from experiments.p418_tamlayan_tamlanan.kontrol import key
from .hazirla import require
from .kisi import compare, compatible, explicit_pair


def tests():
    rules=Rules()
    checks=[]
    def check(ok, label):
        require(ok, "P439 kontrolü · "+label)
        checks.append(label)
    def word(i,*keys,complete=True):
        return Word("P439-S/"+str(i),"örnek",keys,complete)
    def trial(a,b,state="hypothesis"):
        return compare(a,b,compatible(a,b),state,rules)

    for pron,person in [("ben","1_SING"),("sen","2_SING"),("o","3_SING"),
                        ("biz","1_PLUR"),("siz","2_PLUR")]:
        g=key(pron,"CASE_GEN",pos="PRON")
        for n in ("SING","PLUR"):
            for i in (1,2,3):
                target=f"{i}_{n}"
                h=key("nesne","POSS_"+target)
                r=trial(word(0,g),word(1,h))
                check(bool(r["new"])==(person==target) and
                      bool(r["old"])==(person==target=="3_SING"),pron+" / "+target)
    own=key("ben","CASE_GEN",pos="PRON")
    gen=key("ben","CASE_GEN")
    one=key("örnek","POSS_1_SING")
    third=key("örnek","POSS_3_SING")
    other=key("örnek","POSS_3_PLUR")
    bare=key("örnek")
    a=word(0,own,gen)
    b=word(1,one,bare)
    r=trial(a,b)
    check(r["active"] and r["old"]==[] and r["new"]==[[own,one]],"ad ve zamir ayrımı")
    multi=trial(a,word(1,third,one,other))
    check(len(multi["old"])==2 and len(multi["new"])==3 and [gen,other] in multi["new"]
          and [gen,one] not in multi["new"],"üçüncü çoğul ve rakip çiftler")
    check(multi==trial(word(0,gen,own),word(1,other,third,one)),"sıra bağımsızlığı")
    check(not trial(word(0,gen),word(1,one))["new"],"ad üçüncü kişi")
    check(not trial(a,word(1,key("örnek","CASE_ACC")))["new"],"yalnız nesne")
    acc=key("örnek","POSS_1_SING","CASE_ACC")
    q=trial(a,word(1,acc))
    check(not q["active"] and q["new"]==q["old"]==[[own,acc]],"iyelik sonrası belirtme")
    q=trial(a,word(1,one,key("örnek","CASE_ACC")))
    check(not q["active"] and q["new"]==q["old"]==[[own,one]],"hâl rakibi")
    check(not explicit_pair(own,key("örnek","POSS_1_SING","DERIV_LI")),"türetim öncesi iyelik")
    check(not explicit_pair(own,key("yap","VN_MA","POSS_1_SING",pos="VERB",final="NOUN")),"fiilimsi")
    check(explicit_pair(own,key("örnek","NUMBER_PL","POSS_1_SING")),"çoğul ad tekil sahip")
    check(not trial(a,b,"blocked")["new"] and not trial(a,b,"defer")["new"],"kapalı bağ")
    check(trial(a,word(1))["reason"]=="no_candidates","aday yok")
    check(trial(a,word(1,one,complete=False))["reason"]=="incomplete","eksik arama")
    for addr in rules.controls:
        require(trial(Word(addr,"örnek",(own,),True),b)["reason"]=="control",addr)
    check(len(rules.controls)==55,"55 kontrol")
    return checks
