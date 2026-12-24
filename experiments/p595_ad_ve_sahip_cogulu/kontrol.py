"""Sayı ve kişi için yalıtılmış yapay örnekler. Veri paneli kullanılmaz."""
from experiments.p594_karsit_baglam.kontrol import tests as previous
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from .hazirla import require, ARMS
from .karsit import word as w
from .kural import (
    Word, PL, P2, P3, PPL, GEN, DAT, ACC, INS, DIK, STRONG, WEAK, HOLD, REVIEW,
    decide, compare, same_head, paired_change, admitted, evidence_for, poss, frame
)
from .olcum import replay_one


def tests():
    done = ["P594 · "+x for x in previous()]
    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def call(t,paths,L,R=(),lock="",sl=None):
        return decide(t,paths[t.key][0],paths,L,R,sl if sl is not None else L,R,lock)[0]
    def off(v):
        return all(not x["arms"] for x in v.values())
    def both(v,q):
        return all(v[k]["arms"]==[k] and v[k]["alt"]==q.key for k in ARMS)
    def wide(v,q):
        return not v["dar"]["arms"] and v["genis"]["arms"]==["genis"] and v["genis"]["alt"]==q.key

    plural = w("onların","o","PRON",PL,GEN)
    singular = w("onun","o","PRON",GEN)
    adj = w("yeni","yeni","ADJ")
    conj = w("ve","ve","CONJ")
    noun = w("ev","ev","NOUN")
    item = w("bahçe","bahçe","NOUN")
    finite = w("oldu","ol","VERB","TAM_PAST","AGR_3_SING")
    check("Çıplak baş",frame(noun) is None and not same_head(noun,noun))
    check("Boş komşu",frame(Word()) is None)
    check("Çift iyelik geçersiz",not poss(w("x","x","NOUN",P3,PPL)))
    for n,tail in enumerate([(),(DAT,),(INS,)]):
        def form(*tags):
            return w("evleri","ev","NOUN",*tags,*tail)
        a,b,c = form(PL,P3),form(PL,PPL),form(PPL)
        paths = {a.key:[[1]],b.key:[[2]],c.key:[[3]]}
        def test(name,ok):
            check(f"{n} · {name}",ok)
        test("Adın çoğulu korunur",same_head(a,b) and not same_head(a,c))
        for strength in [WEAK,STRONG]:
            evidence=(strength,PPL,"denetim")
            test(f"{strength} sahip uyumu",compare(a,b,evidence)[0]==strength)
            test(f"{strength} çoğulu silme",compare(a,c,evidence)[0]==HOLD)
        strong = call(a,paths,[plural])
        test("Açık tamlayan",both(strong,b))
        test("Seçilen dizi",all(x["ids"]==[2] for x in strong.values()))
        test("Tekil tamlayan",off(call(a,paths,[singular])))
        test("Tamlayan yok",off(call(a,paths,[])))
        test("Eski kararı koru",off(call(a,paths,[plural],lock="önceki karar")))
        test("Kalan aday başı değiştiriyor",off(call(a,{a.key:[[1]],c.key:[[3]]},[plural])))
        test("Yol belirsizliği",off(call(a,{**paths,b.key:[[2],[4]]},[plural])))
        test("Ortak ad dizisi",off(call(a,{**paths,c.key:[[2]]},[plural])))
        test("Sıra etkisiz",strong==call(a,dict(reversed(list(paths.items()))),[plural]))
        test("Geniş sıfat öbeği",wide(call(a,paths,[adj,plural]),b))
        test("Birden çok tamlayan",off(call(a,paths,[adj,plural,conj])))
        test("Ayrı bağlam",off(call(a,paths,[Word(","),plural])))
        test("Komşu ipucu yalnız geniş",wide(call(a,paths,[Word("x")],sl=[plural]),b))
        test("Kök sınırı",not same_head(a,w("evleri","evle","NOUN",PL,PPL,*tail)))
        test("Hâl farkı",not same_head(a,w("evlerini","ev","NOUN",PL,PPL,ACC)))
        if n==0:
            weak = call(a,paths,[conj,noun,item],[adj,noun,finite])
            test("Zayıf sıralı baş",wide(weak,b))
            d = dict(key=b.key,ids=[2],replay=dict(start=a.key,ids=[1],votes=weak))
            old = dict(address="yapay",raw=a.raw,p593_choice=a.key,p593_ids="[1]",genis_effect="kazanım")
            audit = replay_one(old,d,paths)
            test("Kilitsiz denetim",audit["genis_recovered"] and not audit["dar_recovered"])
        if tail==(DAT,):
            test("İşaret sayısından kişi çıkarma",off(call(a,paths,[Word("#")],[w("basarak","bas","VERB","CONV_ARAK")])))
        if tail==(INS,):
            nested = [w("oyunları","oyun","NOUN",PL,P3),noun,conj,w("alanlar","alan","NOUN",PL)]
            test("Öbek içi zayıf ipucu",wide(call(a,paths,nested),b))

    def clause(tag,zero=False):
        route = [(DIK,"ADJ"),("ZERO_NOUN","NOUN")] if zero else [(DIK,"NOUN")]
        return Word("bildiklerini",pack(["bil","VERB",route+[(PL,"-"),(tag,"-"),(ACC,"-")],"NOUN"]))
    t,alias = clause(PPL),clause(PPL,True)
    q,sibling = clause(P3),clause(P3,True)
    paths = {t.key:[[7]],alias.key:[[7]],q.key:[[8]],sibling.key:[[8]]}
    check("Türetim dışı değişiklik",same_head(t,q) and not same_head(t,sibling))
    check("Çift adlaşma",paired_change(t,q,paths) and not paired_change(t,sibling,paths))
    check("Açık kişi ve çift yol",wide(call(t,paths,[singular]),q))
    check("Açık özne olmadan ortak yol",off(call(t,paths,[])))
    check("Çoğul özne ve çoğul seçim",off(call(t,paths,[plural])))
    check("Yalnız yumuşak ipucuyla ortak yol",off(call(t,paths,[Word("x")],sl=[singular])))
    check("Önceki çift eksik",off(call(t,{t.key:[[7]],q.key:[[8]],sibling.key:[[8]]},[singular])))
    check("Fazla rakip",off(call(t,{**paths,clause(P2).key:[[8]]},[singular])))
    check("Çoklu adlaşma yolu",off(call(t,{**paths,alias.key:[[7],[10]]},[singular])))
    check("Bağımsız dizi",both(call(t,{t.key:[[7]],q.key:[[8]]},[singular]),q))
    check("Ortak dizi sabit",off(call(t,{t.key:[[7]],q.key:[[7]]},[singular])))
    check("Nesne önerisi ayrı",evidence_for(w("yolları","yol","NOUN",PL,P3),
          [w("bu","bu","DET")],[w("gördüm","gör","VERB","TAM_PAST","AGR_1_SING")])[0]==REVIEW)
    return done
