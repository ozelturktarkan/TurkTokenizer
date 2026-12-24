"""Koşuda çalışacak küçük karşı örnekler. Hiçbiri doğruluk paydasında yer almaz."""
import json
from .cozum import inspect, nominal, owner, predicates, scope
from .hazirla import require


def tests():
    done=[]
    def check(label,ok):
        require(ok,label)
        done.append(label)
    def key(lemma,start,*seq,end=None):
        return json.dumps([lemma,start,[[e,"NOUN" if e=="ZERO_NOUN" else "-"] for e in seq],
                           end or start],ensure_ascii=False,separators=(",",":"))
    gen=lambda w:key(w,"PRON","CASE_GEN")
    p1,p2="POSS_1_SING","POSS_2_SING"
    acc="CASE_ACC"
    noun=lambda *s:key("kök","NOUN",*s)
    a,b,c=noun(p1,acc),noun("POSS_3_SING"),noun(acc)
    adj=key("kök","ADJ","ZERO_NOUN",p1,acc,end="NOUN")
    verb=key("fiil","VERB","TAM_PAST","AGR_3_SING")
    conv=key("fiil","VERB","CONV_IP",end="ADV")
    part=key("fiil","VERB","PART_DIK",p1,end="NOUN")
    plain=key("sıfat","ADJ")
    first=[gen("ben")]
    def apply(head,between=(),left=first):
        return inspect(left,head,between,(),())["modes"]
    for name,value in (("ben",p1),("sen",p2),("biz","POSS_1_PLUR"),("siz","POSS_2_PLUR"),
                       ("o",None),("kendi",None)):
        check(name,owner(gen(name))==value)
    check("Ad zamir sayılmaz",owner(key("sen","NOUN","CASE_GEN")) is None)
    check("Belirsiz kişi",not apply([a],left=first+[gen("sen")])["person"])
    check("İki okuma tek yola dönüşmez",apply([b,c,a])["person"]==[[first[0],a]])
    check("Uydurma birleşim yok",not apply([b,c])["person"])
    check("Yan tümce başı ayrı",not apply([part])["person"])
    check("İç iyelik taşınmaz",nominal(noun(p1,"REL_KI","ZERO_NOUN",acc))["person"] is None)
    check("İç hâl taşınmaz",nominal(noun("CASE_LOC","REL_KI","ZERO_NOUN",p2))["case"]=="NONE")
    check("Kök türü korunur",len(apply([adj,a,a])["direct"])==2)
    check("Yönelme",nominal(noun(p2,"CASE_DAT"))["case"]=="CASE_DAT")
    check("Ayrılma",nominal(noun(p2,"CASE_ABL"))["case"]=="CASE_ABL")
    check("Bulunma",nominal(noun(p2,"CASE_LOC"))["case"]=="CASE_LOC")
    check("Bitişik uç",scope([])[0]=="direct")
    check("Niteleyici",scope([[plain,noun()]])[0]=="modifier")
    check("İç ad",scope([[noun()]])[0]=="compound")
    check("Rakip yüklem",scope([[plain,noun(),verb]])[0]=="uncertain")
    check("Boş aralık kaydı",scope([[]])[0]=="uncertain")
    check("İç iyelik",scope([[plain,a]])[0]=="uncertain")
    check("Öbek sınırı",not apply([a],[[verb]])["compound"])
    check("Sınırsız karşılaştırma ayrı",bool(apply([a],[[verb]])["person"]))
    check("Fiilimsi ve ad",predicates([conv,noun()])==["nonfinite","other"])
    check("Olası paralellik",inspect(first,[a],[],[[verb]],[[b,c],[conv]])["possible_acc_parallel"])
    check("Yüklem yok",not inspect(first,[a],[],[],[[c],[conv]])["possible_acc_parallel"])
    check("Tek zarf-fiil okuması şart",not inspect(first,[a],[],[[verb]],[[c],[conv,c]])["possible_acc_parallel"])
    check("Boş aday",not apply([])["person"])
    return done
