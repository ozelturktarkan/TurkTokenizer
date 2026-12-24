"""Yapay sözcükler, yollar ve bağlamlar. Gerçek kayıt veya kaynak etiketi okunmaz."""
from types import SimpleNamespace
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p592_dort_grup_kaynak.kontrol import tests as previous
from .hazirla import require,ARMS
from .kural import Word,compare,decide,REVIEW,GEN,PL,P3,PPL,ABL,ACC,DAT,LOC,DIK
from .izler import views,signature,choice_signature,across
from .olcum import details,metrics


def tests():
    done = ["P592 · "+x for x in previous()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)
    def w(root,pos,*tags,end=None,raw=None):
        chain = [tag if isinstance(tag,tuple) else (tag,"-") for tag in tags]
        return Word(raw or root,pack([root,pos,chain,end or pos]))
    def call(t,q,left,right,sl=None,sr=None,lock="",before=(),after=(),paths=None):
        pool = {t.key:[[1]],q.key:[[2]]} if paths is None else paths
        return decide(t,[1],pool,left,right,left if sl is None else sl,right if sr is None else sr,
                      lock,before,after)
    def off(pair):
        return not any(v["arms"] for v in pair[0].values())
    def broad(pair):
        return not pair[0]["dar"]["arms"] and pair[0]["genis"]["arms"]==["genis"]
    def both(pair):
        return all(pair[0][k]["arms"]==[k] for k in ARMS)
    def review(pair):
        return off(pair) and pair[0]["genis"]["mode"]=="inceleme"

    adj = w("uzun","ADJ",raw="Uzun")
    noun = w("uzun","NOUN",raw="Uzun")
    head = w("yol","NOUN",raw="Yol")
    verb = w("bit","VERB","TAM_PAST","AGR_3_SING")
    adv = w("bugün","ADV")
    punct = Word(",")
    quote = Word("'")
    first = w("ertesi","ADJ",raw="Ertesi")
    alt = w("erte","NOUN",P3)
    tail = [w("hafta","NOUN"),adv,verb]
    check("Zaman başı",both(call(first,alt,[],tail)))
    check("Yüzeyde Türkçe harf düşmesi",both(call(first,alt,[],[Word("gunde"),adv,verb])))
    check("Zaman başı olmadan",off(call(first,alt,[],[head,adv,verb])))
    check("Yüklem olmadan",off(call(first,alt,[],tail[:2])))
    check("Kök farkı",off(call(first,w("gün","NOUN",P3),[],tail)))
    check("Yanlış iyelik",off(call(first,w("erte","NOUN",PPL),[],tail)))
    check("Alıntı başı",broad(call(adj,noun,[quote,quote],[head,quote,quote,verb])))
    check("Kapanmamış alıntı",off(call(adj,noun,[quote,quote],[head,quote,verb])))
    check("Başlık dışı",off(call(adj,noun,[],[head,verb])))
    past = w("evvelden","ADV")
    past_root = w("evvel","NOUN",ABL)
    obj = w("kitap","NOUN",ACC)
    check("Ayrılma ve zaman",broad(call(past,past_root,[obj],[verb])))
    check("Zaman dar koşulu",off(call(past,past_root,[head],[verb])))
    check("Eski seçim",off(call(first,alt,[],tail,lock="koruma")))
    check("Komşu ipucu",broad(call(first,alt,[],[Word("x"),adv,verb],sr=tail)))

    def plural(root,*extra):
        return w(root,"NOUN",PL,P3,*extra),w(root,"NOUN",PPL,*extra)
    a,b = plural("kitap",GEN)
    author = w("kitap","NOUN",("N_AGENT","NOUN"),PL,LOC)
    cond = w("i","VERB","TAM_COND","AGR_3_SING")
    vn = w("ol","VERB",("VN_MA","NOUN"),P3,end="NOUN")
    check("Kişi adı aynı kökte",broad(call(a,b,[cond,author],[obj,head,vn])))
    check("Eksik çoğul kişi",off(call(a,b,[cond,head],[obj,head,vn])))
    take = w("yan","NOUN",P3,DAT)
    check("Liste bağı",broad(call(a,b,[head,punct],[take,adj],before=[noun])))
    check("Virgül tek başına yetmez",off(call(a,b,[head,punct],[take,adj])))
    pl = w("araç","NOUN",PL,P3)
    poss = w("araç","NOUN",PL,PPL)
    ls = [vn,w("gibi","ADP"),head,w("ve","CONJ"),noun]
    check("Sıralı örnekleme",broad(call(pl,poss,ls,[Word(";")])))
    check("Sınır eksik",off(call(pl,poss,ls,[verb])))
    check("Tek örnek",off(call(pl,poss,ls[:3],[punct])))
    check("Eş görevden sahip çıkarma",off(call(pl,poss,[w("ve","CONJ"),noun,head],[verb])))
    check("İkinci kişiyi zorlama",off(call(w("yan","NOUN",P3,DAT),w("yan","NOUN","POSS_2_SING",DAT),[],[quote])))

    part = w("git","VERB",("PART_AN","ADJ"),end="ADJ")
    report = w("gör","VERB",(DIK,"NOUN"),P3,ACC,end="NOUN")
    acc = w("araç","NOUN",PL,ACC)
    pool = {pl.key:[[1]],poss.key:[[2]],acc.key:[[3]]}
    d = call(pl,acc,[part],[report,verb],paths=pool)
    check("İç nesne ayrı inceleme",review(d) and d[1][acc.key][0][0]==REVIEW)
    check("Niteleme olmadan iç nesne yok",not review(call(pl,acc,[head],[report,verb])))
    check("Aday sırası etkisiz",d==call(pl,acc,[part],[report,verb],paths=dict(reversed(list(pool.items())))))
    fut = w("git","VERB",("PART_FUT","ADJ"),end="ADJ")
    finite = w("git","VERB","TAM_FUT","AGR_3_SING")
    left = [adv,w("nasıl","ADV"),head]
    modal = w("dene","VERB",("VN_MA","NOUN"),ABL,end="NOUN")
    neg = w("ol","VERB","POLARITY_NEG","TAM_AOR","AGR_3_SING")
    check("Çekimli gelecek incelemesi",review(call(fut,finite,left,[modal,neg])))
    check("İpucuyla bulunan okuma uygulanmaz",review(call(fut,finite,left,[Word(),neg],sr=[modal,neg])))
    check("İç soru eksik",not review(call(fut,finite,[adv,head],[modal,neg])))
    adp,opt = w("göre","ADP"),w("gör","VERB","TAM_OPT","AGR_3_SING")
    x = call(adp,opt,[w("göz","NOUN")],[w("sil","VERB",("VN_IS","NOUN"),DAT,end="NOUN")])
    check("Eksik ikilemeye sözcük eklenmez",off(x) and x[0]["dar"]["family"]=="eksilti")

    def inflect(p):
        return w("yap","VERB",(DIK,"NOUN"),PL,p,ACC,end="NOUN")
    other = w("ver","VERB",(DIK,"NOUN"),PL,PPL,ACC,end="NOUN")
    parallel = [other,w("de","VERB","TAM_PAST","AGR_3_PLUR")]
    both_forms = call(inflect(PPL),inflect(P3),[],[punct],after=parallel)
    check("Paralel yan cümle",off(both_forms) and both_forms[0]["genis"]["family"]=="paralel")
    check("Yüklem sayısı",call(inflect(PPL),inflect(P3),[],[punct],after=[other,verb])[0]["genis"]["family"]!="paralel")
    units = [SimpleNamespace(group=7,kind="WORD") for _ in range(5)]
    words = [head,punct,other,verb,punct]
    check("Virgül sonrası",across(units,words,[1],1)==[other,verb])
    check("Virgül öncesi",across(units,words,[1],-1)==[head])
    check("Virgül yok",not across(units,words,[2],1))
    units[2].group=8
    check("Grup sınırı",not across(units,words,[1],1))

    opts = {first.key:[[1]],alt.key:[[2]],head.key:[[3]]}
    for label,bad in [("Çoklu",[[2],[3]]),("Boş",[]),("Eksik",[[]]),("Aynı",[[1]]),("Ortak",[[3]])]:
        check(label+" dizi korunur",off(call(first,alt,[],tail,paths={**opts,alt.key:bad})))
    check("Aday uydurma",off(call(first,alt,[],tail,paths={first.key:[[1]]})))
    votes,proof = call(first,alt,[],tail)
    base = [dict(start=0,end=6,route="MORPH",chosen=first.key,ids=[1],keys=sorted(opts))]
    trace = {"0":dict(key=first.key,ids=[1],start=0,end=6,lock="",decisions=votes,evidence=proof)}
    output = views(base,trace)
    check("Taban korunur",base==output["p592"] and base[0]["ids"]==[1])
    check("Karar fiziksel diziyi izler",output["genis"][0]["ids"]==output["genis"][0]["chosen_ids"]==[2])
    check("Özetler güncellenir",signature(base)!=signature(output["dar"]) and
          choice_signature(base)!=choice_signature(output["dar"]))
    trial = dict(address="x",raw="araçları",group="I",reference=poss.key,p592_choice=pl.key,
                 dar_choice=pl.key,genis_choice=pl.key)
    items = []
    details(trial,dict(key=pl.key,ids=[1],evidence=d[1],before=[],after=[]),
            [dict(key=k,paths=v) for k,v in pool.items()],pool,[2],items)
    check("Üçüncü aday sayımı",trial["other_keys"]==1 and trial["diagnostics"][0]["key"]==acc.key)
    check("İnceleme seçim sayılmaz",sum(x["review_only"] for x in items)==1 and not items[-1]["genis_chosen"])
    check("Ortak dizi ayrı tür",metrics([dict(x_morph=False,x_token=True)],"x","test")["token_only"]==1)
    return done
