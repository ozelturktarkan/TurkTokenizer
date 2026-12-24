"""Yapay başlar, ilgi eki, yüklem sınırı ve iki farklı karar düzeyi."""
from experiments.p595_ad_ve_sahip_cogulu.kontrol import tests as previous
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from .hazirla import require, ARMS
from .karsit import word as w
from .kural import Word, PL, GEN, DAT, INS, ACC, P3, PPL, DIK, decide, poss, same_head
from .olcum import replay_one


def tests():
    done = ["P595 · "+x for x in previous()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)
    def call(t,pool,L,R,sl=None,sr=None,lock=""):
        return decide(t,pool[t.key][0],pool,L,R,sl if sl is not None else L,
                      sr if sr is not None else R,lock)[0]
    def off(v):
        return all(not z["arms"] for z in v.values())
    def wide(v,q):
        return not v["dar"]["arms"] and v["genis"]["arms"]==["genis"] and v["genis"]["alt"]==q.key
    pron = w("onların","o","PRON",PL,GEN)
    single = w("onun","o","PRON",GEN)
    gen = w("ekiplerin","ekip","NOUN",PL,GEN)
    predicate = w("çıktı","çık","VERB","TAM_PAST","AGR_3_SING")
    first = w("ulaştık","ulaş","VERB","TAM_PAST","AGR_1_PLUR")
    copula = w("güzeldi","güzel","ADJ","COP_PAST","AGR_3_SING")
    nominal = w("ev","ev","NOUN")
    adj = w("mavi","mavi","ADJ")
    conj = w("ve","ve","CONJ")
    for i,tail in enumerate([(),(DAT,),(INS,)]):
        def form(*x):
            return w("renkleri","renk","NOUN",*x,*tail)
        def test(label,ok):
            check(f"{i} · "+label,ok)
        a,b,c = form(PL,P3),form(PL,PPL),form(PPL)
        pool = {a.key:[[1]],b.key:[[2]],c.key:[[3]]}
        local = call(a,pool,[gen],[predicate])
        test("Ad tamlayan ve yüklem",wide(local,b) and local["genis"]["basis"]=="bağ")
        test("Dar kolun zamir sınırı",local["dar"]["proposed"] and local["dar"]["basis"]=="ad")
        test("Zamir ve yüklem",all(z["arms"] and z["alt"]==b.key for z in call(a,pool,[pron],[predicate]).values()))
        test("Kök ve sayı",same_head(a,b) and not same_head(a,c) and poss(b)==PPL)
        test("Sıra bağımsızlığı",local==call(a,dict(reversed(list(pool.items()))),[gen],[predicate]))
        for n,edge in enumerate([[],[Word(".")],[nominal,predicate],[adj],[copula],[Word(","),predicate]]):
            v = call(a,pool,[gen],edge)
            test(f"Yüklemden ayrı {n}",off(v) and all(x["proposed"] and x["alt"]==b.key
                  and not x["ids"] and x["basis"]=="yüklem" for x in v.values()))
        test("İpucuna dayalı tamlayan",off(call(a,pool,[Word("a")],[predicate],sl=[gen])))
        test("İpucuna dayalı yüklem",off(call(a,pool,[gen],[Word("b")],sr=[predicate])))
        test("Sıfattan önceki zamir",off(call(a,pool,[adj,pron],[predicate])))
        test("Tekil sahip",off(call(a,pool,[single],[predicate])))
        test("Bağlaç sınırı",off(call(a,pool,[gen,conj],[predicate])))
        test("Genitif yok",off(call(a,pool,[nominal],[predicate])))
        test("Eksik rakip",off(call(a,{a.key:[[1]],c.key:[[3]]},[gen],[predicate])))
        test("Eski müdahale",off(call(a,pool,[gen],[predicate],lock="koru")))
        test("Ortak ad dizisi",off(call(a,{**pool,c.key:[[2]]},[gen],[predicate])))
        test("Birinci kişi ve hâl",off(call(a,pool,[gen],[first]))==bool(not tail))
        if not tail:
            L = [conj,nominal,w("bina","bina","NOUN")]
            v = call(a,pool,L,[adj,nominal,predicate])
            test("Ortak zayıf öneri",wide(v,b) and v["genis"]["basis"]=="ortak")
            d = dict(key=b.key,ids=[2],replay=dict(start=a.key,ids=[1],votes=v))
            old = dict(address="yapay",raw=a.raw,p593_choice=a.key,p593_ids="[1]",genis_effect="kazanım")
            audit = replay_one(old,d,pool)
            test("Kilitsiz seçim",audit["genis_recovered"] and not audit["dar_recovered"])
        if tail==(INS,):
            L = [w("odaları","oda","NOUN",PL,P3),nominal,conj,w("binalar","bina","NOUN",PL)]
            v = call(a,pool,L,[Word("'")])
            test("İç içe tamlama",wide(v,b) and v["genis"]["basis"]=="ortak")

    def clause(tag,zero=False):
        chain = [(DIK,"ADJ"),("ZERO_NOUN","NOUN")] if zero else [(DIK,"NOUN")]
        return Word("yazdıklarını",pack(["yaz","VERB",chain+[(PL,"-"),(tag,"-"),(ACC,"-")],"NOUN"]))
    a,b = clause(PPL),clause(P3)
    c,d = clause(PPL,True),clause(P3,True)
    pool = {a.key:[[1]],b.key:[[2]],c.key:[[1]],d.key:[[2]]}
    v = call(a,pool,[single],[first])
    check("Adlaşma ve açık yüklem",wide(v,b) and v["genis"]["basis"]=="bağ")
    check("Adlaşma ve yardımcı fiil arası",off(call(a,pool,[single],[nominal,predicate])))
    check("Adlaşma ve uzak aktarım",off(call(a,pool,[single],[Word(","),predicate])))
    check("Adlaşma ve özne yok",off(call(a,pool,[],[predicate])))
    check("Adlaşma ve eksik yol",off(call(a,{a.key:[[1]],b.key:[[2]],d.key:[[2]]},[single],[first])))
    check("Adaylar ters sırada",v==call(a,dict(reversed(list(pool.items()))),[single],[first]))
    return done
