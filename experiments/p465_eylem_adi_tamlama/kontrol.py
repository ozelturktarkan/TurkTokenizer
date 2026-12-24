"""Küçük karşı örnekler. Yalnız BASLAT.cmd içindeki kullanıcı koşusunda çalışır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p464_eylem_adi_yerel_bag.bag import batch
from .bag import inspect, extended
from .hazirla import require


def tests():
    rules, passed = Rules(), []

    def check(name, value):
        require(value and name not in passed, name)
        passed.append(name)

    def key(root, pos, *tags, end=None):
        return json.dumps([root, pos, [[t, "-"] for t in tags], end or pos], ensure_ascii=False)

    def run(seq, i=0, *, deny=None, cut=None, br=None, bad=None):
        units, text = [], ""
        for j, (word, keys) in enumerate(seq):
            if j:
                text += "\n" if j == br else " "
            units.append(dict(raw=word, index=j, start=len(text), end=len(text)+len(word),
                              kind="WORD" if keys else "PUNCTUATION", address=f"örnek/{j}",
                              group=None if j==deny else int(cut is not None and j>=cut),
                              keys=keys, complete=bool(keys) and j!=bad))
            text += word
        x = next(batch([dict(code="örnek", units=units, text=text, doc="d", order=1)], rules))
        q = x["results"].get(i)
        return inspect(x, i, q["ortak"], rules) if q else {}

    def idle(seq, **params):
        t = run(seq, **params)
        return not t or t["ortak"]["role"] == "defer"

    name = key("diz", "VERB", "VN_MA", end="NOUN")
    ban = key("diz", "VERB", "POLARITY_NEG", "TAM_IMP", "AGR_2_SING")
    plain = key("dizme", "NOUN")
    x = ("dizme", [name, ban])
    both = ("dizme", [plain, name, ban])
    h = key("hata", "NOUN", "POSS_3_SING")
    head = ("hatası", [h, key("hata", "NOUN", "CASE_ACC")])
    old = run([both, head])
    joint = old["ortak"]
    check("Önce yalnız türetim", old["p464"]["supported"] == [name])
    check("Yalın aday ve türetim", set(joint["supported"]) == {name, plain})
    check("Olumsuz emir ayrı", ban not in joint["supported"])
    check("Dallar ayrı uçlarda", [v["branch"] for v in joint["alternatives"]] == ["K08.2","K03.3"])
    check("Üçüncü kişi başı", joint["heads"] == [h] and joint["anchor"] == "örnek/1")
    check("Yalın ad aşaması", old["yalin"] == joint == old["ek_fiil"])
    check("Sıra değişse de aynı", run([("dizme",[ban, name, plain]),head])["ortak"] == joint)
    check("Yeni yol üretme", run([x,head])["ortak"]["supported"] == [name])
    check("Yalnız yalın ad", not run([("dizme",[plain]),head]))
    check("Yalın baş yeterli değil", idle([both,("hata",[key("hata","NOUN")])]))
    check("Salt belirtme", idle([x,("hatayı",[key("hata","NOUN","CASE_ACC")])]))
    check("Yalnız kayıt", not joint["applied"])
    p3, p2 = "POSS_3_SING", "POSS_2_SING"
    cop = ("COP_GENERAL", "AGR_3_SING")
    good = key("araç","NOUN",p3,*cop,end="VERB")
    acc = key("araç","NOUN","CASE_ACC",*cop,end="VERB")
    second = key("araç","NOUN",p2,*cop,end="VERB")
    cv = ("aracıdır",[good, acc, second])
    states = run([x,cv])
    check("Eski son tür engeli", states["yalin"]["role"] == "defer")
    check("Ek fiil", states["ek_fiil"]["heads"] == [good] and states["ortak"] == states["ek_fiil"])
    check("İkinci kişi", idle([x,("aracındır",[second])]))
    check("Ek fiil ve belirtme", idle([x,("aracıdır",[acc])]))
    check("Ek sırası", not extended(key("ad","NOUN",*cop,p3,end="VERB"),"ek_fiil"))
    check("Yanlış son tür", not extended(key("ad","NOUN",p3,*cop),"ek_fiil"))
    check("Farklı yüklem kişisi", not extended(key("ad","NOUN",p3,"COP_GENERAL","AGR_1_SING",end="VERB"),"ek_fiil"))
    check("Çoğul ad ve iyelik", extended(key("ad","NOUN","NUMBER_PL","POSS_3_PLUR",*cop,end="VERB"),"ek_fiil"))
    check("Ayrı anahtarları birleştirme", not any(extended(k,"ek_fiil") for k in [h,acc]))
    check("Uyarılı bağlam", idle([("Sakın",[key("sakın","ADV")]),x,cv], i=1))
    check("Gerçek emir", run([("Sakın",[key("sakın","ADV")]),both,(".",[])],1)["ortak"]["role"]=="K08.3")
    check("Tekil emir belirsiz", idle([both,(".",[])]))
    ve = ("ve",[key("ve","CONJ")])
    peer = ("donanım",[key("donanım","NOUN")])
    outer = ("sorunları",[key("sorun","NOUN","NUMBER_PL","CASE_ACC")])
    suffix = ("CASE_LOC","REL_KI_ADJ")
    prefix = ("PART_AN","ZERO_NOUN","NUMBER_PL")
    ka = key("bileş","VERB",*prefix,p3,*suffix,end="ADJ")
    kp = key("bileş","VERB",*prefix,p3,"CASE_LOC","REL_KI_PRON",end="PRON")
    ki = ("bileşenlerindeki",[ka, kp, key("bileş","VERB",*prefix,p2,*suffix,end="ADJ")])
    seq = [x, ve, peer, ki, outer]
    result = run(seq)
    z = result["ortak"]
    check("Karma bağ son aşamada", result["ek_fiil"]["role"] == "defer" and z["role"]=="K08.2")
    check("Ortak baş adresi", z["anchor"] == "örnek/3" and z["heads"]==[ka])
    check("İki ayrı belirten", [v["position"] for v in z["alternatives"]]==["örnek/0","örnek/2"])
    check("Dış ad", z["peer"]["outer"]=="örnek/4" and z["peer"]["outer_keys"]==outer[1])
    check("Kapsam zorlanmaz", z["scope_open"] and not z["applied"])
    check("Dış ad eksik", idle(seq[:-1]))
    check("Zamir olan ki", idle([x,ve,peer,("evdeki",[kp]),outer]))
    check("Adlaşma yolu yok", not extended(key("gel","VERB",p3,*suffix,end="ADJ"),"ki"))
    check("Bulunma gerekli", not extended(key("ad","NOUN",p3,"REL_KI_ADJ",end="ADJ"),"ki"))
    check("Bağlaç adayı yok", idle([x,("ve",[key("ve","NOUN")]),peer,ki,outer]))
    check("Karşıtlık", idle([x,("ama",[key("ama","CONJ")]),peer,ki,outer]))
    check("Yalın eş yok", idle([x,ve,("güzel",[key("güzel","ADJ")]),ki,outer]))
    check("İki eylem adı", idle([x,ve,both,ki,outer]))
    check("Yasaklanan baş", idle(seq,deny=3))
    check("Eksik niteleyici", idle(seq,bad=2))
    check("Korunan bağlaç", idle(seq,deny=1))
    check("Satır sonu", idle(seq,br=2))
    check("Öbek sınırı", idle(seq,cut=3))
    check("Noktalama", idle([x,(",",[]),ve,peer,ki,outer]))
    check("Önceki iki işlem", run([x,ve,x,head])["ortak"]==run([x,ve,x,head])["p464"])
    return passed
