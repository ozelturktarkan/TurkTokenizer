"""Karşı örnekler ve maskeleme denetimleri yalnız kullanıcı koşusunda çalışır."""
import json
from .bag import evaluate
from .olcum import shape
from .izler import following
from .hazirla import require


def tests():
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def key(r,p,*ts,end=None):
        return json.dumps([r,p,[[t,"-"]for t in ts],end or p],ensure_ascii=False)
    def w(raw,*keys,group=0,complete=True):
        return dict(raw=raw,keys=list(keys),word=bool(keys),complete=complete,group=group)
    move=key("çık","VERB","TAM_AOR","CONV_KEN",end="ADV")
    twin=key("çık","VERB","TAM_AOR","COP_WHILE",end="ADV")
    rival=key("çıkar","NOUN","CONV_KEN",end="ADV")
    target=w("çıkarken",move,twin,rival)
    read=key("oku","VERB","TAM_AOR","CONV_KEN",end="ADV")
    book=w("okurken",read,key("okur","NOUN","COP_WHILE",end="ADV"))
    gap=dict(w("Adres"),word=True)
    frozen=w('Başlık"ı',group=None)
    place=w("evde",key("ev","NOUN","CASE_LOC"))
    obj=w("yemek",key("yemek","NOUN"))
    may=w("yiyebilirsin",key("ye","VERB","ABILITY","TAM_AOR","AGR_2_SING"))
    ordinary=w("yedi",key("ye","VERB","TAM_PAST","AGR_3_SING"))
    neg=w("yiyemezsin",key("ye","VERB","ABILITY","POLARITY_NEG","TAM_AOR","AGR_2_SING"))
    before=w("bu",key("bu","DET"))
    noun=w("yolcu",key("yolcu","NOUN"))
    dat=w("eve",key("ev","NOUN","CASE_DAT"))
    local=[gap,target,place,obj,may]
    def proof(seq,later=()):
        return evaluate(seq,1,later)[1]
    modes,p=evaluate(local,1)
    check("Eski erteleme",not modes["base"]["paths"])
    check("Sağ kanıt",p and p["scope"]=="aynı" and p["index"]==4 and p["head_keys"]==may["keys"])
    check("Fiziksel çift",modes["safe"]==modes["both"] and modes["safe"]["paths"]==[move,twin])
    check("Sol aday eklenmez",not gap["keys"])
    check("Hareket dışı fiil",not proof([gap,book,place,obj,may]))
    check("Yalnız ad",not proof([gap,w("çıkar",rival),place,obj,may]))
    check("Yalnız mevcut fiil yolu",proof([gap,w("çıkarken",move),place,obj,may])["paths"]==[move])
    check("Belirleyici",not proof([before]+local[1:]))
    check("Eksik hedef",not proof([gap,dict(target,complete=False),place,obj,may]))
    check("Yer gerekli",not proof([gap,target,dat,obj,may]))
    check("Nesne gerekli",not proof([gap,target,place,dat,may]))
    check("Yeterlik gerekli",not proof(local[:-1]+[ordinary]))
    check("Olumsuz yeterlik",not proof(local[:-1]+[neg]))
    check("İlk yüklemi geçme",not proof([gap,target,ordinary,place,obj,may]))
    check("Araya virgül",not proof([gap,target,place,w(","),obj,may]))
    check("Eksik arama sonrası yüklem",not proof([gap,target,dict(place,complete=False),obj,may]))
    check("Ayrı grup",not proof(local[:-1]+[dict(may,group=1)]))
    check("Pencere sınırı",not proof([gap,target]+[obj]*5+[place,obj,may]))
    q=w('"')
    report=w("diye",key("diye","ADP"))
    voice=w("seslendi",key("seslen","VERB","TAM_PAST","AGR_3_SING"))
    mutter=w("mırıldanıp",key("mırılda","VERB","VOICE_PASS","CONV_IP",end="ADV"))
    dur=w("duruyordu",key("dur","VERB","TAM_PROG1","COP_PAST","AGR_3_SING"))
    start=[noun,target,w(";"),q,obj,w("!")]
    later=[noun,q,report,mutter,dur]
    direct=[noun,q,report,voice]
    modes,p=evaluate(start,1,later)
    check("Alıntı tek kayıtta yetmez",not proof(start))
    check("Alıntı ikinci aşamada kapalı",not modes["safe"]["paths"] and modes["base"]==modes["safe"])
    check("Aktarım ve süreklilik",p and p["index"]==4 and p["scope"]=="sonraki" and p["head_keys"]==dur["keys"])
    check("Zarf-fiil başı ve çift yol",modes["both"]["paths"]==[move,twin])
    check("Doğrudan aktarım",proof(start,direct)["index"]==3)
    check("Araç sözcüğü olmadan olmaz",not proof(start,[noun,q,voice]))
    check("İlgisiz yüklem",not proof(start,[noun,q,report,ordinary]))
    check("Süreklilik dışı yüklem",not proof(start,later[:-1]+[ordinary]))
    check("İlk kayıtta kapanmış",not proof(start+[q],later))
    check("Kapanmayan alıntı",not proof(start,[noun,report,voice]))
    check("Çift kapanış",not proof(start,direct+[q]))
    check("Tırnak çifti uyuşmazlığı",not proof(start,[noun,w("»"),report,voice]))
    check("Eşleşen kıvrık tırnak",bool(proof([noun,target,w(","),w("“"),obj],[noun,w("”"),report,voice])))
    check("Boş aktarım",not proof(start,direct[1:]))
    check("Eksik baş araması",not proof(start,direct[:-1]+[dict(voice,complete=False)]))
    check("Kapanış sonrası farklı grup",not proof(start,direct[:-1]+[dict(voice,group=3)]))
    check("Açılış farklı grupta",not proof([noun,target,w(","),dict(q,group=1),obj],direct))
    check("Önceki destek değişmez",evaluate([dat]+start[1:],1,later)[0]["base"]==evaluate([dat]+start[1:],1,later)[0]["both"])
    intro=[frozen,book,w(","),q,noun,w(".")]
    say=w("demekten",key("de","VERB","INF_MAK","CASE_ABL",end="NOUN"))
    self_obj=w("kendimi",key("kendi","PRON","POSS_1_SING","CASE_ACC"))
    cannot=w("alamadım",key("al","VERB","ABILITY","POLARITY_NEG","TAM_PAST","AGR_1_SING"))
    quoted=[noun,q,say,self_obj,cannot]
    check("Mastar ve dönüşlü nesne",proof(intro,quoted)["paths"]==[read])
    check("Alıntı sol metinden bağımsız",proof(intro,quoted)==proof([gap]+intro[1:],quoted))
    check("Korunan birim değişmez",frozen["group"] is None and not frozen["word"] and not frozen["keys"])
    check("Dönüşlü nesne gerekli",not proof(intro,[noun,q,say,obj,cannot]))
    check("Ayrılma gerekli",not proof(intro,[noun,q,dat,self_obj,cannot]))
    check("Yeterlikli almama gerekli",not proof(intro,quoted[:-1]+[ordinary]))
    check("Başka belge",not following("1.2.3",{"1.3.4":later}))
    check("Kayıt atlama yok",not following("1.2.3",{"1.2.5":later}))
    check("Sadece ardışık kayıt",following("1.2.3",{"1.2.4":later,"1.2.5":direct})==later)
    check("Tasarım kaydına bağ yok",not following("X/N1",{"X/N2":direct}))
    check("Son etiketi ayır",shape([twin,move])=="yalnız son etiket")
    check("Kök ve tür farkını koru",shape([twin,rival])=="diğer çoklu")
    return passed
