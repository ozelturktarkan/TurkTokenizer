"""Sözleşme sınamaları yalnız kullanıcı koşusunda yürütülür."""
from experiments.p418_tamlayan_tamlanan.kontrol import key
from .hazirla import require
from .ozel import compare, permit


def tests():
    checks=[]
    def check(ok,label):
        require(ok,label)
        checks.append(label)
    def pron(name):
        return key(name,"CASE_GEN",pos="PRON")
    def head(*events):
        return key("örnek",*events,pos="PROPN")
    tags=("POSS_1_SING","POSS_2_SING","POSS_3_SING","POSS_1_PLUR","POSS_2_PLUR","POSS_3_PLUR")
    for i,name in enumerate(("ben","sen","o","biz","siz")):
        for j,tag in enumerate(tags):
            check(permit(pron(name),head(tag))==(i==j and i!=2),name+" / "+tag)
    a=pron("ben")
    p="POSS_1_SING"
    h=head(p)
    check(permit(a,head("NUMBER_PL",p)),"ad çoğulu")
    for case in ("CASE_ACC","CASE_GEN","CASE_DAT","CASE_LOC","CASE_ABL","CASE_INS"):
        check(not permit(a,head(p,case)),case)
    check(not permit(a,key("örnek",p)),"ortak ad")
    check(not permit(key("ben","CASE_GEN"),h),"ad okuması")
    check(not permit(key("ben",pos="PRON"),h),"ilgi yok")
    check(not permit(a,key("örnek",p,pos="NOUN",final="PROPN")),"başlangıç türü")
    check(not permit(a,key("örnek",p,pos="PROPN",final="NOUN")),"son tür")
    check(not permit(a,head("VN_MA",p)),"başka olay")
    third=[key("örnek","CASE_GEN"),head("POSS_3_SING")]
    right=[a,h]
    t=dict(state="hypothesis",active=True,signals=["dis_hal_yok"],applied=False,
           new=[third],before_person=[third,right],pairs=[third,right])
    r=compare(t,"hypothesis")
    check(r["base"]==[third] and r["added"]==[right] and len(r["after"])==2,"rakip korunur")
    check(not compare(dict(t,active=False),"hypothesis")["added"],"dal kapalı")
    check(not compare(dict(t,before_person=[third]),"hypothesis")["added"],"başka çiftten taşıma yok")
    check(not compare(t,"defer")["after"],"ertelenmiş bağ")
    check(not compare(dict(t,state="blocked"),"hypothesis")["after"],"engellenmiş bağ")
    return checks
