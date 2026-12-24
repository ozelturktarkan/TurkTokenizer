"""Yalnız yapay verilerle karar, seçim ve sabit dizi kontrolleri."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p590_fiil_ve_token.kontrol import tests as previous
from .hazirla import require, ARMS
from .kural import Word, DIK, FUT, WITH, GEN, DAT, ABL, LOC, ACC, P3, P2PL, decide, family, support
from .izler import views, signature, choice_signature
from .olcum import matches, metrics


def tests():
    done = ["P590 · "+x for x in previous()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def word(root,pos,*tags,end=None):
        seq = [x if isinstance(x,tuple) else (x,"-") for x in tags]
        return Word(root,pack([root,pos,seq,end or pos]))

    def part(end,tag=DIK,person=P3,stem="gör",extra=()):
        return word(stem,"VERB",*extra,(tag,end),person,end=end)

    def n(*tags):
        return word("kayıt","NOUN",*tags)

    adj,noun = part("ADJ"),part("NOUN")
    fut,fa = part("NOUN",FUT,P2PL),part("ADJ",FUT,P2PL)
    wa,wz = (word("özen","NOUN",(WITH,e),end=e) for e in ("ADJ","ADV"))
    zero = word("gör","VERB",(DIK,"ADJ"),("ZERO_NOUN","NOUN"),P3,end="NOUN")
    check("İki yönlü tür",family(adj,noun)==family(noun,adj)==DIK)
    check("Gelecek sıfat-fiili",family(fut,fa)==FUT)
    check("Zarf yönü",family(wa,wz)==WITH and not family(wz,wa))
    check("Sıfır ekli adlaşma dışarıda",not family(adj,zero))
    check("Kök değişemez",not family(adj,part("NOUN",stem="bil")))
    check("Çatı değişemez",not family(noun,part("ADJ",extra=(("VOICE_PASS","VERB"),))))
    check("Çatı sabitken",family(*(part(e,extra=(("VOICE_CAUS","VERB"),)) for e in ("ADJ","NOUN")))==DIK)
    check("İyelik değişemez",not family(adj,part("NOUN",person=P2PL)))
    check("Başka kişi kapsam dışı",not family(part("NOUN",FUT),part("ADJ",FUT)))
    check("Başka ek kapsam dışı",not family(noun,fa))
    check("Boş anahtar",not family(Word(),adj))
    check("Aynı anahtar",not family(adj,adj))
    check("Ek dışındaki değişim",not family(adj,word("gör","VERB",(DIK,"ADJ"),P3,end="NOUN")))

    own = word("ayşe","PROPN",GEN)
    end = Word(".")
    verb = word("bit","VERB","TAM_PAST","AGR_3_SING")
    action = word("bekle","VERB","TAM_NEC","AGR_2_PLUR")
    cond = word("dinle","VERB","TAM_COND","AGR_3_SING")
    adjective = word("yeni","ADJ")
    adv = word("daha","ADV")
    conj = word("ve","CONJ")
    vn = word("çiz","VERB",("VN_MA","NOUN"),end="NOUN")
    vgen = word("çiz","VERB",("VN_MA","NOUN"),GEN,end="NOUN")
    converb = word("bak","VERB",("CONV_KEN","ADV"),end="ADV")
    check("Özel tamlayan ve ayrı yüklem",support(DIK,noun,[own],[n(),verb])[0]==2)
    check("Çekimli başta ertele",not support(DIK,noun,[own],[n(ACC),verb])[0])
    check("Yüklem zorunlu",not support(DIK,noun,[own],[n()])[0])
    check("İyelikli içerik",support(DIK,part("ADJ",stem="ol"),[n(P3)],
          [word("iddia","NOUN",P3,GEN)])[0]==2)
    check("İçerik başı olmadan",not support(DIK,part("ADJ",stem="ol"),[n(P3)],[n(P3,GEN)])[0])
    check("Gelecek ve kişi",support(FUT,fut,[n()],[n(ACC),converb,action])[0]==2)
    check("Uyumsuz kişi",not support(FUT,fut,[n()],[n(ACC),converb,verb])[0])
    check("Yinelenen eylem adı",support(FUT,fut,[vn],[vgen,adv,adjective,vn])[0]==2)
    check("Farklı baş",not support(FUT,fut,[vn],[vgen,adv,adjective,n()])[0])
    check("Koşullu eylem",support(WITH,wa,[adv],[cond])[0]==2)
    check("Zarf kanıtı yok",not support(WITH,wa,[n()],[cond])[0])
    check("Sıradan ad",not support(WITH,wa,[adv],[n(),verb])[0])
    maybe = [
        (WITH,wa,[word("ile","ADP")],[n(),word("et","VERB","TAM_AOR","AGR_2_SING"),end]),
        (DIK,adj,[n(GEN)],[adjective,n(GEN),word("seç","VERB",("VN_MA","NOUN"),P3,end="NOUN")]),
        (DIK,adj,[],[word("iki","NUM"),adjective,n("CASE_INS"),adjective,n(GEN)]),
        (DIK,adj,[n(ABL)],[n(P3),n(DAT),word("gel","VERB",("CONV_IP","ADV"),end="ADV"),verb]),
        (DIK,adj,[n(P3,ACC)],[n(P3,LOC),adjective,n(),verb]),
        (DIK,adj,[conj],[n(P3),n(P3,LOC),word("bak","VERB",("CONV_MADAN","ADV"),end="ADV"),verb]),
        (DIK,adj,[n(GEN),conj,n(GEN)],[n(GEN),adv,adjective,
             word("anla","VERB",(DIK,"NOUN"),P3,ACC,end="NOUN")])]
    for i,args in enumerate(maybe):
        score,_,note = support(*args)
        check("Alternatif yorum "+str(i+1),score==1 and note)
    ids = [12,14]
    paths = {k.key:[ids] for k in (noun,adj,zero)}
    def votes(pool=paths,locked=False,l=None,r=None):
        left = [own] if l is None else l
        right = [n(),verb] if r is None else r
        return decide(noun,ids,pool,left,right,[own],[n(),verb],locked)
    def off(v):
        return not any(x["arms"] for x in v.values())
    v = votes()
    check("İki kolda tek alternatif",all(v[k]["arms"]==[k] and v[k]["alt"]==adj.key for k in ARMS))
    check("Aday sırası değişmez",v==votes(dict(reversed(list(paths.items())))))
    check("Önceki müdahale kilitli",off(votes(locked=True)))
    check("İkinci fiziksel yol",off(votes({**paths,adj.key:[ids,[1]]})))
    check("Sıralama farkı",off(votes({**paths,adj.key:[ids[::-1]]})))
    check("Çok yollu taban",off(votes({**paths,noun.key:[ids,[1]]})))
    check("Eksik tür üretilmez",off(votes({noun.key:[ids],zero.key:[ids]})))
    weak = votes(l=[])
    check("Ek ipucu sadece genişte",not weak["dar"]["arms"] and weak["genis"]["hint"] and weak["genis"]["arms"])
    _,t,l,r = maybe[1]
    v2 = decide(t,ids,paths,l,r,l,r,False)
    check("Çift yorum dar kolu değiştirmez",not v2["dar"]["arms"] and v2["genis"]["arms"] and v2["genis"]["note"])
    base = [dict(start=0,end=3,route="MORPH",chosen=noun.key,ids=ids,keys=sorted(paths))]
    entry = dict(start=0,end=3,key=noun.key,ids=ids,raw="gör",decisions=v,peers=sorted(paths),locked=False)
    view = views(base,{"0":entry})
    check("Token kimliği korunur",all(signature(s)==signature(base) for s in view.values()))
    check("Seçim kimliği değişir",choice_signature(view["dar"])!=choice_signature(base))
    check("Taban korunur",base[0]["chosen"]==noun.key and base==view["p590"])
    for k,change in enumerate((dict(locked=True),dict(ids=[14,12]),dict(peers=[noun.key]))):
        try:
            views(base,{"0":dict(entry,**change)})
        except ValueError:
            check("Geçersiz iz engeli "+str(k),True)
        else:
            raise ValueError("Geçersiz iz kabul edildi")
    check("Eş dizi ayrı tür",matches(noun.key,ids,adj.key,ids)==(False,True))
    z = metrics([dict(x_morph=False,x_token=True),dict(x_morph=True,x_token=True)],"x","yapay")
    check("Tür ve dizi payı",z["morph_ok"]==1 and z["token_ok"]==2 and z["token_only"]==1)
    return done
