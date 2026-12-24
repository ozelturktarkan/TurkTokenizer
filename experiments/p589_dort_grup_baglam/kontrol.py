"""Kullanıcının başlatıcısında eski kontroller, yeni karşıt örnekler ve yol denetimleri."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p588_ile_ve_ozel_ad.kontrol import tests as previous
from .hazirla import ARMS, require
from .kural import Word, support, resolve, decide, PL, P3, PPL, P2, GEN, ACC, DAT, LOC, DIK, ZERO


def tests():
    done = ["P588 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,root=None,end=None):
        return Word(raw,pack([root or raw,pos,[[t,"-"] for t in tags],end or pos]))

    def grade(t,q,L=(),R=()):
        return support(t,q,L,R)[0]

    books = w("kitaplarını","NOUN",PL,P3,ACC,root="kitap")
    joint = w("kitaplarını","NOUN",PPL,ACC,root="kitap")
    gen = w("Deniz'in","PROPN",GEN,root="deniz")
    rel = w("evdeki","NOUN",LOC,"REL_KI_ADJ",end="ADJ")
    ve = w("ve","CONJ")
    person = w("Ece","PROPN")
    inf = w("okumak","VERB","INF_MAK",end="NOUN")
    pair = [rel,gen,ve,person]
    check("Ortak sahip",grade(books,joint,pair,[inf])==2)
    check("Eksik sahip",not grade(books,joint,pair[:3],[inf]))
    check("Tamlayan yok",not grade(books,joint,[rel,person,ve,person],[inf]))
    check("Kök farklı",not grade(books,w("kitaplarını","NOUN",PPL,ACC,root="ev"),pair,[inf]))
    check("Nesne dış hâli yok",not grade(books,w("kitapları","NOUN",PPL,root="kitap"),pair,[inf]))
    check("Eylem adı olmadan",not grade(books,joint,pair,[person]))
    check("İkinci kişiyi değiştirme",not grade(w("kitaplarını","NOUN",PL,P2,ACC),joint,pair,[inf]))
    ask = w("mi","PART")
    past = w("bitti","VERB","TAM_PAST","AGR_3_SING")
    a,b = w("işlerin","NOUN",PL,GEN),w("işlerin","NOUN",PL,P2)
    check("Yüklem sonrası soru",grade(a,b,[ask,past],[Word("?")])==1)
    check("Soru arkasında tamlanan",not grade(a,b,[ask,past],[books,Word("?")]))
    check("Yüklem yok",not grade(a,b,[ask],[Word("?")]))
    event = w("girdiklerini","VERB",DIK,PL,PPL,ACC,end="NOUN")
    singular = w("girdiklerini","VERB",DIK,PPL,ACC,end="NOUN")
    dat = w("salona","NOUN",DAT)
    contrast = w("ama","CONJ")
    time = w("saat","NOUN")
    check("Zaman karşıtlığı",grade(event,singular,[dat],[contrast,time])==2)
    check("Bağlaç olmadan",not grade(event,singular,[dat],[time]))
    check("İyelikli yönelme",not grade(event,singular,[w("odasına","NOUN",P3,DAT)],[contrast,time]))
    check("Farklı fiil kökü",not grade(event,w("girdiklerini","VERB",DIK,PPL,ACC,root="kal",end="NOUN"),[dat],[contrast,time]))
    check("Eksik tümleç",not grade(event,singular,[],[contrast,time]))
    check("Zaman yok",not grade(event,singular,[dat],[contrast,books]))
    adj = w("eksiği","ADJ",ZERO,P3,root="eksik",end="NOUN")
    nom = w("eksiği","NOUN",P3,root="eksik")
    count = [w("personel","NOUN"),w("civarında","NOUN",P3,LOC),w("yüz","NUM")]
    exists = w("bulunuyor","VERB","TAM_PROG1","AGR_3_SING",root="bulun")
    check("Miktar ve varlık",grade(adj,nom,count,[exists])==2)
    check("Miktar yok",not grade(adj,nom,count[:2],[exists]))
    check("Başka yüklem",not grade(adj,nom,count,[past]))
    check("İyelik hâli karıştırma",not grade(adj,w("eksiği","NOUN",ACC,root="eksik"),count,[exists]))
    action = w("çalıştırma","VERB","VOICE_CAUS","VN_MA",end="NOUN")
    obj = w("makine","NOUN")
    det = w("bir","DET")
    title = w("dersi","NOUN",P3,root="ders")
    flat = w("çalıştırma","NOUN")
    check("Etkinlik önünde eylem adı",grade(flat,action,[obj,det],[title])==2)
    check("Etkinlik başı yok",not grade(flat,action,[obj,det],[obj]))
    check("Nesne yok",not grade(flat,action,[det],[title]))
    low,quality = w("az","ADV"),w("az","ADJ")
    more = w("daha","ADV")
    comparison = [more,ve,w("fazla","ADJ"),more]
    pred = [w("da","CONJ"),w("olabilir","VERB","ABILITY","TAM_AOR","AGR_3_SING",root="ol")]
    check("Paralel derece",grade(low,quality,comparison,pred)==2)
    check("İkinci derece yok",not grade(low,quality,comparison[:3],pred))
    check("Başka yüklemde derece",not grade(low,quality,comparison,[pred[0],past]))
    lately,adv = w("yeni","ADJ"),w("yeni","ADV")
    subjects = w("paketler","NOUN",PL)
    because = w("geldiğinden","VERB",DIK,P3,"CASE_ABL",end="NOUN")
    check("Nedensel yan cümle",grade(lately,adv,[subjects],[because])==2)
    check("Niteleme önünde zarf seçme",not grade(lately,adv,[subjects],[obj]))
    check("İle ve edilgen sıfat-fiil",not grade(w("ile","ADP"),w("ile","CONJ"),[obj],
          [w("verilen","VERB","VOICE_PASS","PART_AN",end="ADJ")]))
    check("Boş komşu",not grade(adj,nom))
    check("Aynı aday",not grade(low,low,comparison,pred))
    check("Eksik aday",not grade(low,Word(),comparison,pred))

    def option(k,seq,local=0,wide=0):
        return dict(key=k,paths=seq,local=local,wide=wide,local_reason="yerel",wide_reason="ek")

    start = option(low.key,[[1]])
    strong = option(quality.key,[[2]],2,2)
    weak = option(quality.key,[[2]],1,1)
    def pick(entry,arm="dar",extra=(),lock=""):
        items = [start,entry,*extra]
        result = resolve(low,items,arm,lock)
        require(resolve(low,items[::-1],arm,lock)==result,"P589 aday sırası")
        return result

    check("İki kolda güçlü aday",all(pick(strong,k)["ids"]==[2] for k in ARMS))
    check("Ek destek yalnız genişte",not pick(weak)["arms"] and pick(weak,"genis")["arms"]==["genis"])
    check("İki rakip",not pick(strong,"genis",[option("x",[[3]],0,1)])["arms"])
    check("Kimlik paylaşımı",not pick(option(quality.key,[[1]],2,2))["arms"])
    check("Üçüncü adayla aynı yol",not pick(strong,extra=[option("x",[[2]])])["arms"])
    check("Birden çok yol",not pick(option(quality.key,[[2],[3]],2,2))["arms"])
    check("Yol eksik",not pick(option(quality.key,[],2,2))["arms"])
    check("İkileme kilidi",not pick(strong,lock="ikileme")["arms"])
    trace = dict(key=books.key,lock="",scores=[option(books.key,[[1]]),option(joint.key,[[2]])],
                 decisions={"ipucu":{"arms":[]}})
    def votes(d,prev=False):
        return decide(books,d,prev,pair[:3]+[Word("Ece")],[inf],pair,[inf])["decisions"]
    check("Komşu ipucunu ayır",not votes(trace)["dar"]["arms"] and votes(trace)["genis"]["ids"]==[2])
    check("Önceki müdahale",not votes(trace,True)["genis"]["arms"])
    check("P587 kararı",not votes(dict(trace,decisions={"ipucu":{"arms":["ipucu"]}}))["genis"]["arms"])
    check("P588 farklı taban",not votes(dict(trace,key=joint.key))["genis"]["arms"])
    return done
