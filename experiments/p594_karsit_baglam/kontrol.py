"""Yalnız yapay sözcükler ve uydurma kimlik dizileriyle denetim."""
from experiments.p593_baglam_ve_ucuncu_okuma.kontrol import tests as previous
from .hazirla import require, ARMS
from .kural import (
    Word, PL, GEN, P2, P3, PPL, DAT, ACC, INS, DIK, PART, ADP, FIN, OPT,
    STRONG, WEAK, REVIEW, HOLD, owner, compatible, decide, evidence_for
)
from .karsit import word as w, carries, pairs, probe


def tests():
    done = ["P593 · "+x for x in previous()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)
    def call(t,q,left=(),right=(),lock="",sl=None,sr=None,paths=None):
        pool = {t.key:[[10]],q.key:[[11]]} if paths is None else paths
        return decide(t,[10],pool,left,right,left if sl is None else sl,right if sr is None else sr,lock)[0]
    def off(v):
        return not any(v[k]["arms"] for k in ARMS)
    def broad(v):
        return not v["dar"]["arms"] and v["genis"]["arms"]==["genis"]
    def both(v):
        return all(v[k]["arms"]==[k] for k in ARMS)
    you = w("senin","sen","PRON",GEN)
    he = w("onun","o","PRON",GEN)
    many = w("onların","o","PRON",PL,GEN)
    pl = w("çocukların","çocuk","NOUN",PL,GEN)
    name = w("Ada'nın","Ada","PROPN",GEN)
    check("İlgi ekli kişi",owner(you)==P2 and owner(he)==P3 and owner(many)==PPL)
    check("Açık adlı tamlayan",owner(pl)==PPL and owner(name)==P3)
    check("Eksik ilgi eki",not owner(w("çocuklar","çocuk","NOUN",PL)))
    check("Başka kişi",not owner(w("benim","ben","PRON",GEN)))
    check("İç iyelik",not owner(w("evinin","ev","NOUN",P3,GEN)))
    check("Sıfatı ad sayma",not owner(w("sarının","sarı","ADJ",GEN)))
    t = w("evine","ev","NOUN",P3,DAT)
    q = w("evine","ev","NOUN",P2,DAT)
    conj = w("ve","ve","CONJ")
    check("İkinci kişi",both(call(t,q,[you])))
    check("Tekil kişi korunur",off(call(t,q,[he])))
    check("Kök korunur",off(call(t,w("evine","evin","NOUN",P2,DAT),[you])))
    check("Hâl korunur",off(call(t,w("evini","ev","NOUN",P2,ACC),[you])))
    check("İlgi zinciri",off(call(t,q,[you,name])))
    check("Ortak tamlayan engeli",off(call(t,q,[you,conj])))
    check("Ayraç ötesi",off(call(t,q,[Word(","),you])))
    check("Kapanan alıntı",off(call(t,q,[Word("...")],[Word("'")])))
    check("Komşu ipucu",broad(call(t,q,[Word("senin")],sl=[you])))
    check("Açık yerel kanıt üstün",off(call(t,q,[he],sl=[you])))
    check("Önceki müdahale",off(call(t,q,[you],lock="sabit")))
    check("Çoklu fiziksel yol",off(call(t,q,[you],paths={t.key:[[10]],q.key:[[11],[12]]})))
    check("Ortak token kimliği",off(call(t,q,[you],paths={t.key:[[10]],q.key:[[10]]})))
    check("Yolsuz seçim",off(call(t,q,[you],paths={t.key:[[10]],q.key:[]})))
    check("Kayıp taban",off(call(t,q,[you],paths={t.key:[[9]],q.key:[[11]]})))
    p = w("evleri","ev","NOUN",PL,P3)
    a = w("evleri","ev","NOUN",PL,PPL)
    b = w("evleri","ev","NOUN",PPL)
    c = w("evleri","ev","NOUN",PL,ACC)
    pool = {p.key:[[10]],a.key:[[11]],b.key:[[12]]}
    v = call(p,a,[many],paths=pool)
    check("Aynı sahip, farklı ad çokluğu",off(v) and v["dar"]["mode"]=="rakip")
    check("Aday sırası",call(p,a,[many],paths=dict(reversed(list(pool.items()))))==v)
    noun = w("plan","plan","NOUN")
    zero = w("kat","kat","NOUN")
    adj = w("iyi","iyi","ADJ")
    verb = w("oldu","ol","VERB","TAM_PAST","AGR_3_SING")
    past = w("gördüm","gör","VERB","TAM_PAST","AGR_1_SING")
    L,R = [conj,noun,zero],[adj,noun,verb]
    check("Eş görevli başta zayıf aktarım",broad(call(p,a,L,R,paths=pool)))
    check("Ek silmeye kapalı",off(call(p,b,L,R)))
    check("Yüklemsiz sıralama",off(call(p,a,L,R[:2])))
    x,y = (w("evleriyle","ev","NOUN",PL,tag,INS) for tag in (P3,PPL))
    chain = [p,noun,conj,w("parklar","park","NOUN",PL)]
    check("Öbekten çoğulluk aktarımı",broad(call(x,y,chain)))
    check("Tek başına iç çoğul",off(call(x,y,chain[:2])))
    check("İşaret dizisi",evidence_for(w("evlerine","ev","NOUN",PL,P3,DAT),
          [Word("#")],[w("yürüyerek","yürü","VERB","CONV_ARAK")])[1]=="işaret")
    check("Yapay biçim ve rol bağımsız",carries(c,ACC) and not carries(p,ACC))
    det = w("bu","bu","DET")
    diag = call(p,c,[det],[past])
    check("Nesne yalnız incelemede",off(diag) and diag["genis"]["mode"]=="inceleme")
    check("İç nesne",evidence_for(p,[w("artan","art","VERB","PART_AN")],
          [w("gördüğünü","gör","NOUN",DIK,P3,ACC),verb])[:2]==(REVIEW,ACC))
    from experiments.p563_uc_sistem_dev_web.hazirla import pack
    def clause(owner,zero=False):
        extra = [(DIK,"ADJ"),("ZERO_NOUN","NOUN")] if zero else [(DIK,"NOUN")]
        return Word("bildiklerini",pack(["bil","VERB",extra+[(PL,"-"),(owner,"-"),(ACC,"-")],"NOUN"]))
    u,j,z = clause(PPL),clause(P3),clause(P3,True)
    check("Ortak adlaşma",compatible(u,j,P3) and compatible(u,z,P3))
    check("Adlaşma ve ortak dizi",off(call(u,j,[he],paths={u.key:[[10]],j.key:[[11]],z.key:[[11]]})))
    check("Paralel öbek",evidence_for(u,[],[Word(",")],[u,w("gördüler","gör","VERB","TAM_PAST","AGR_3_PLUR")])[1]=="paralel")
    check("Örtük yan cümle öznesi",evidence_for(u,[],[Word(",")])[0]==HOLD)
    part = Word("bulacak",pack(["bul","VERB",[("PART_FUT","ADJ")],"ADJ"]))
    fut = w("bulacak","bul","VERB","TAM_FUT","AGR_3_SING")
    obj = w("yolu","yol","NOUN",ACC)
    who = w("kim","kim","PRON")
    check("Ad başı",evidence_for(part,[obj],[noun,verb])[:2]==(STRONG,PART))
    check("Çekimli soru",evidence_for(part,[obj,who],[Word("?")])[:2]==(REVIEW,FIN))
    check("Üçüncü okuma uygulanmaz",off(call(part,fut,[obj,who],[Word("?")])))
    adp = w("göre","göre","ADP")
    opt = w("göre","gör","VERB","TAM_OPT","AGR_3_SING")
    wish = w("keşke","keşke","ADV")
    check("İlgeç ve yönelme",evidence_for(adp,[t],[adj])[:2]==(STRONG,ADP))
    check("Dilek ipucu",evidence_for(adp,[obj,wish],[Word("!")])[:2]==(WEAK,OPT))
    check("Dilek yalnız geniş",broad(call(adp,opt,[obj,wish],[Word("!")])))
    check("Eksik dilek kanıtı",off(call(adp,opt,[obj],[Word("!")])))
    check("İkileme tahmini",off(call(adp,opt,[w("göz","göz","NOUN")],[w("gelişine","gel","NOUN","VN_IS",P3,DAT)])))
    votes,_,sg = probe(t,[10],{t.key:[[10]],q.key:[[11]]},[adj,you],[verb])
    check("Yapay bağlamın okuma yönü",both(votes) and sg[1]==P2)
    f = pairs()
    check("Karşıt çiftlerin şeması",len(f)==8 and all(len(pair)==2 and pair[0][2]!=pair[1][2]
          and all(left and right for left,right,role in pair) for pair in f.values()))
    return done
