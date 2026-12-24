"""Sözleşme kontrolleri yalnız kullanıcı koşusunda çalışır."""
from experiments.p418_tamlayan_tamlanan.kontrol import key
from .ayrim import decide,MODES
from .hazirla import require


def tests():
    names=[]
    def check(v,label):
        require(v,label)
        names.append(label)
    def case(lemma,tag):
        return key(lemma,"CASE_GEN",pos=tag)
    def check_edge(pairs,keys,sign=(),gate="hypothesis",complete=True):
        return decide(pairs,gate,set(keys),complete,set(sign))["modes"]
    for stem,person in (("ben","1_SING"),("sen","2_SING"),("biz","1_PLUR"),("siz","2_PLUR")):
        own=case(stem,"PRON")
        n=case("ayrı","NOUN")
        q=[n,key("varlık","POSS_3_SING")]
        for tag in ("NOUN","PROPN"):
            p=[own,key("baş","POSS_"+person,pos=tag)]
            r=check_edge([q,p],[n,own])
            check(all(r[m]==[p] for m in MODES[1:]),person+" "+tag)
        empty=check_edge([q],[n,own])
        check(empty["agreement"]==empty["form"]==[q] and not empty["cautious"],person+" kanıt yok")
    pron=case("ben","PRON")
    noun=case("ben","NOUN")
    neutral=case("nesne","NOUN")
    h=key("baş","POSS_3_SING")
    a=[noun,h]
    b=[pron,key("öge","POSS_1_SING","CASE_ACC")]
    x=check_edge([a],[noun,pron],[noun])
    check(x["agreement"]==[a] and not x["form"],"özel ilgi tanığı")
    check(check_edge([a],[noun,pron])["form"]==[a],"tanıksız aynı kök")
    check(check_edge([[neutral,h]],[neutral,pron],[neutral])["form"]==[[neutral,h]],"farklı kök")
    check(check_edge([a,b],[noun,pron])["agreement"]==[b],"dış hâl")
    check(check_edge([a],[noun],[noun])["cautious"]==[a],"zamir yok")
    check(check_edge([a],[noun,case("o","PRON")])["cautious"]==[a],"üçüncü kişi zamiri")
    check(check_edge([a],[noun,key("ben",pos="PRON")])["cautious"]==[a],"zamirde ilgi yok")
    check(check_edge([a],[noun,pron,case("sen","PRON")])["cautious"]==[a],"çelişkili kişi")
    check(check_edge([a],[noun,pron],[noun],complete=False)["cautious"]==[a],"eksik arama")
    check(check_edge([a],[noun,pron],[noun],gate="supported")["cautious"]==[a],"destekli bağ")
    check(check_edge([],[noun,pron],gate="blocked")["cautious"]==[],"kapalı bağ")
    check(check_edge([],[noun,pron],gate="defer")["cautious"]==[],"ertelenmiş bağ")
    c=[case("ad","PROPN"),h]
    check(check_edge([c,b],[c[0],pron])["cautious"]==sorted([c,b]),"özel ad rakibi")
    c=[noun,key("ad","POSS_3_PLUR","CASE_DAT")]
    d=[pron,key("baş","POSS_1_SING")]
    check(check_edge([c,b,d],[noun,pron])["agreement"]==sorted([b,d]),"çoklu kişi çiftini koru")
    check(check_edge([a,b],[noun,pron])==check_edge([b,a],[pron,noun]),"sıra bağımsızlığı")
    # Kasıtlı karşı örnek. Ad kastedildiğinde bu verilerle yalnız zamiri seçmek güvenli olamaz.
    hypothetical=check_edge([a],[noun,pron])
    check(hypothetical["form"]==[a] and not hypothetical["cautious"],"olası ad okumasını erteleme maliyeti")
    return names
