"""Yapay örnekler. Deney korpusunu veya inceleme notlarını okumaz."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p591_sabit_dizi_tur.kontrol import tests as previous
from .hazirla import require,ARMS
from .kural import Word,group,gen_name,coordinated,support,decide,bind_pairs,PAIR_LOCK,PL,P3,PPL,GEN,ACC,DAT,LOC
from .izler import views,signature,choice_signature
from .olcum import metrics


def tests():
    done = ["P591 · "+s for s in previous()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(root,pos,*tags,end=None,raw=None):
        chain = [tag if isinstance(tag,tuple) else (tag,"-") for tag in tags]
        return Word(raw or root,pack([root,pos,chain,end or pos]))

    def propose(t,q,left,right,lock="",paths=None,sl=None,sr=None):
        return decide(t,[1],paths if paths is not None else {t.key:[[1]],q.key:[[2]]},
                      left,right,left if sl is None else sl,right if sr is None else sr,lock)

    def off(x):
        return not any(v["arms"] for v in x.values())

    def wide(x):
        return not x["dar"]["arms"] and x["genis"]["arms"]==["genis"]

    def both(x):
        return all(x[k]["arms"]==[k] for k in ARMS)

    end = Word(".")
    ask = Word("?")
    adj = w("mutlu","ADJ")
    adv = w("özenle","ADV")
    cause = ("VOICE_CAUS","VERB")
    tags = ("TAM_PROG1","AGR_3_SING")
    simple = w("işlet","VERB",*tags)
    derived = w("işle","VERB",cause,*tags)
    check("Kök ilk ayrım",group(simple,derived)=="root")
    check("Ettirgen karşıt",wide(propose(simple,derived,[adv],[ask])))
    check("Farklı kök",off(propose(simple,w("söyle","VERB",cause,*tags),[adv],[ask])))
    check("Ek sırası",off(propose(simple,w("işle","VERB",*tags,cause),[adv],[ask])))
    check("Soru eksik",off(propose(simple,derived,[adv],[end])))
    check("İpucu kısıtı",wide(propose(simple,derived,[Word()],[ask],sl=[adv])))
    tail = ("POLARITY_NEG","TAM_AOR",("CONV_KEN","ADV"))
    local = w("bulun","VERB",*tail,end="ADV")
    alt = w("bul","VERB",("VOICE_PASS","VERB"),*tail,end="ADV")
    noun = w("madde","NOUN")
    loc = w("oda","NOUN",LOC)
    exists = w("var","ADJ")
    check("Edilgen rakip",wide(propose(local,alt,[noun],[loc,exists])))
    check("Karşıtlık yok",off(propose(local,alt,[noun],[loc,end])))
    check("Önceki müdahale",off(propose(local,alt,[noun],[loc,exists],"eski")))

    nom = w("mutlu","NOUN")
    person = w("biri","PRON",GEN)
    vn = ("VN_MA","NOUN")
    name = w("ol","VERB",vn,P3,DAT,end="NOUN")
    conv = w("ol","VERB",("CONV_ARAK","ADV"),end="ADV")
    check("Son tür ayrımı",group(adj,nom)=="pos")
    check("Ad yüklemi adayı",wide(propose(adj,nom,[person],[name,noun,conv])))
    check("Tamlayan eksik",off(propose(adj,nom,[noun],[name,noun,conv])))
    obj = w("yazı","NOUN",ACC)
    say = w("say","VERB","TAM_PAST","AGR_1_SING")
    no,none = w("yok","ADJ"),w("yok","NOUN")
    check("Birleşik yüklem",wide(propose(no,none,[obj],[say,end])))
    check("Nesne eksik",off(propose(no,none,[noun],[say,end])))
    item = w("eski","NOUN",PL,"CASE_INS")
    sub = w("eski","ADJ",("ZERO_NOUN","NOUN"),PL,"CASE_INS",end="NOUN")
    check("Kök türü ayrımı",group(item,sub)=="pos")
    check("Adlaşma ve araç",wide(propose(item,sub,[adj],[person,loc])))
    check("Ön niteleme eksik",off(propose(item,sub,[],[person,loc])))

    one,many = (w("gel","VERB",vn,PL,p,end="NOUN") for p in (P3,PPL))
    link = w("ve","CONJ")
    pair = [adj,Word("Ece’nin"),link,Word("İpek")]
    check("Ek karşıtlığı",group(one,many)=="suffix")
    check("Özel ad tamlayanı",gen_name(Word("Can'ın")) and gen_name(Word("Ece’nin")))
    check("Kesme dışı",not gen_name(Word("evin")) and not gen_name(Word("Ece'den")))
    check("Sıralı tamlayan",coordinated(pair))
    check("Sıralı adlar",both(propose(one,many,pair,[])))
    check("Tekil sahibi koru",off(propose(one,many,pair[:2],[])))
    check("Kişiyi koru",off(propose(one,w("gel","VERB",vn,PL,"POSS_2_PLUR",end="NOUN"),pair,[])))
    check("Ad sayısını koru",off(propose(one,w("gel","VERB",vn,PPL,end="NOUN"),pair,[])))
    check("Sınırda dur",not coordinated([adj,pair[1],end,link,pair[3]]))
    a,b = w("omuz","NOUN",PL,P3),w("omuz","NOUN",PPL)
    check("İşteş gönderim",wide(propose(a,b,[adv,Word("birbirlerini")],[simple,end])))
    check("İşteşlik eksik",off(propose(a,b,[adv],[simple,end])))
    extra = w("gel","VERB","TAM_IMP")
    opts = {many.key:[[2]],one.key:[[1]],extra.key:[[3]]}
    first = propose(one,many,pair,[],paths=opts)
    check("Sıra bağımsızlığı",first==propose(one,many,pair,[],paths=dict(reversed(list(opts.items())))))
    for label,bad in [("Çoklu",[[2],[3]]),("Boş",[]),("Eksik",[[]]),("Aynı",[[1]]),("Ortak",[[3]])]:
        check(label+" fiziksel dizi",off(propose(one,many,pair,[],paths={**opts,many.key:bad})))
    check("Alternatif eklenemez",off(propose(one,many,pair,[],paths={one.key:[[1]]})))

    base = w("hızlı","ADJ")
    new = w("hızlı","ADV")
    half = Word("Hızlı",base.key)
    part = w("git","VERB",("PART_AN","ADJ"),end="ADJ")
    def make_pair(block=False):
        sound = [noun,part]
        return {"0":dict(peer="1",decisions=propose(half,new,[],[base,*sound],PAIR_LOCK)),
                "1":dict(peer="0",decisions=propose(base,new,[half],sound,"sabit" if block else PAIR_LOCK))}
    pair1 = make_pair()
    bind_pairs(pair1)
    check("İkileme iki yön",all(both(t["decisions"]) for t in pair1.values()))
    broken = make_pair(True)
    bind_pairs(broken)
    check("Tek taraflı değişim engeli",all(off(t["decisions"]) for t in broken.values()))
    check("Üçlü yineleme",off(propose(base,new,[base],[base,noun,part],PAIR_LOCK)))
    check("Noktalama engeli",off(propose(base,new,[],[base,end,noun,part],PAIR_LOCK)))
    check("Ardışık yüklem",off(propose(base,new,[],[base,part],PAIR_LOCK)))
    check("İkinci okuma",wide(propose(base,new,[],[base,noun,noun,simple],PAIR_LOCK)))
    check("Zarfı ada çevirme",off(propose(new,w("hızlı","NOUN"),[],[new,noun,part],PAIR_LOCK)))
    spans = [dict(start=i*6,end=i*6+5,chosen=base.key,keys=[base.key,new.key],route="MORPH",ids=[1])
             for i in range(2)]
    for i,s in enumerate(spans):
        pair1[str(i)].update(key=base.key,ids=[1],start=s["start"],end=s["end"],lock=PAIR_LOCK)
    projected = views(spans,pair1)
    check("Taban yerinde",projected["p591"]==spans and all(s["ids"]==[1] for s in spans))
    check("İki fiziksel yol",all(s["ids"]==s["chosen_ids"]==[2] for s in projected["genis"]))
    check("Kimlik değişimi",signature(projected["dar"])!=signature(spans) and
          choice_signature(projected["dar"])!=choice_signature(spans))
    check("Etiket ve dizi ayrımı",metrics([dict(x_morph=True,x_token=False)],"x","s")["morph_only"]==1)
    return done
