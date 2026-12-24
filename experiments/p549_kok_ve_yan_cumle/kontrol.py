"""Kullanıcı başlattığında çalışır. Kayıt adresi ve eğitim etiketi kullanılmaz."""
from .bag import Word,path,pairs,pair_for,side,inspect,physical,evidence,root_test,select
from .hazirla import require
from .olcum import metrics,transition
from .tarama import source_unit
import json


def checks():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    from context_p21 import source_view
    ctx,bounds,by_unit=source_view([{"raw":"Bu"},{"raw":"kitap"},{"raw":"güzel."}])
    head=source_unit(ctx,bounds,by_unit,1,"örnek/1")
    check("Boşluk sonrası birim ve sözcük sırası",bounds[1][2]!=1 and head is ctx.units[bounds[1][2]]
          and ctx.words(head)[head.index]=="kitap")
    core=source_unit(ctx,bounds,by_unit,2,"örnek/2")
    check("Noktalamalı sözcükte tek çekirdek",bounds[2][2] not in by_unit and ctx.words(core)[core.index]=="güzel")
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[s if isinstance(s,tuple)else (s,"-") for s in tags],end or pos],ensure_ascii=False)
    def dik(end,root="yaz",poss="POSS_1_SING",prefix=()):
        return key(root,"VERB",*prefix,("PART_DIK",end),poss,end=end)
    def w(raw,*keys):
        return Word(raw,tuple(path(k)for k in keys))
    n,a=dik("NOUN"),dik("ADJ")
    other=key("yazı","NOUN")
    pool=pairs([other,n,a])
    check("Tek eş çift",pool==[(n,a)])
    check("Ters sıraya dayanıklılık",pool==pairs([a,n,other]))
    check("Başka kök",not pairs([n,dik("ADJ","oku")]))
    check("Başka kişi",not pairs([n,dik("ADJ",poss="POSS_2_SING")]))
    check("Farklı çatı",not pairs([n,dik("ADJ",prefix=(("VOICE_PASS","VERB"),))]))
    check("İki ayrı çift",len(pairs([n,a,dik("NOUN","gel"),dik("ADJ","gel")]))==2)
    check("Dış hâl korunur",not pairs([n,key("yaz","VERB",("PART_DIK","ADJ"),"POSS_1_SING","CASE_ACC",end="ADJ")]))
    check("Adlaşma rakip sayılmaz",not pairs([a,key("yaz","VERB",("PART_DIK","ADJ"),("ZERO_NOUN","NOUN"),"POSS_1_SING",end="NOUN")]))
    check("Çift dışı ilk tercih",pair_for(other,pool) is None and side(other,pool[0])=="other")
    check("Tür adları",side(n,pool[0])=="NOUN" and side(a,pool[0])=="ADJ")
    def answer(first=n,right=(),left=(),extra=()):
        return select(first,inspect(left,right,[n,a,*extra]))
    def noun(text,root,*tags):
        return w(text,key(root,"NOUN",*tags))
    gen=key("yazı","NOUN","CASE_GEN")
    own=noun("rengini","renk","POSS_3_SING","CASE_ACC")
    det=w("bu")
    book=noun("kitabı","kitap","CASE_ACC")
    thought=noun("fikrini","fikir","POSS_3_SING","CASE_ACC")
    verb=w("gördü",key("gör","VERB","TAM_PAST","AGR_3_SING"))
    report=w("bildirildi",key("bildir","VERB",("VOICE_PASS","VERB"),"TAM_PAST","AGR_3_SING"))
    check("Bağımsız ilgi yolu",answer(right=[own],extra=[gen])["broad"]==gen)
    check("Kök yalnız taslak",answer(right=[own],extra=[gen])["selected"]==n)
    check("Tamlama yok",not root_test([], [book],[gen])["choice"])
    check("Belirleyici aşımı",root_test([], [det,own],[gen])["choice"]==gen)
    check("İki ad kökü",not root_test([], [own],[gen,key("başka","NOUN","CASE_GEN")])["choice"])
    check("İkinci tekil iyelik ilgi değil",not root_test([], [own],[key("ad","NOUN","POSS_2_SING")])["options"])
    check("Açık kişi sınırı",not root_test([w("senin")],[own],[gen])["choice"])
    check("İyelik ve ad ayrı yollarda",not root_test([], [w("sesi",key("ses","NOUN","CASE_ACC"),
          key("ses","VERB","POSS_3_SING",end="NOUN"))],[gen])["choice"])
    dependent=w("geldiği",dik("NOUN","gel","POSS_3_SING"))
    check("Yan cümlenin öznesi",root_test([det],[dependent],[gen])["choice"]==gen)
    check("Yüklemden geçme",not root_test([det],[verb,dependent],[gen])["choice"])
    check("Sınırdan geçme",not root_test([det],[w(","),dependent],[gen])["choice"])
    check("Ad kökü tekrarı",root_test([], [own,noun("yazı","yazı")],[gen])["echo"])
    check("Eksik arama",not root_test([], [Word("rengini",own.paths,False)],[gen])["choice"])
    check("Tek ad yeterli değil",answer(right=[book])["selected"]==n)
    check("Niteleme olasılığı",answer(right=[book])["broad"]==a)
    check("Düşünce içeriği",answer(a,[thought])["broad"]==n)
    check("Soyut ad tek başına yetmez",answer(a,[thought])["selected"]==a)
    check("Pasif aktarım",answer(a,[report])["selected"]==n)
    check("Kök belirsizliğinde ertele",answer(a,[report],extra=[gen])["selected"]==a)
    check("Ayrı yollarda edilgenlik ve çekim",answer(a,[w("bildirildi",
        key("bildir","VERB",("VOICE_PASS","VERB")),key("gel","VERB","TAM_PAST","AGR_3_SING"))])["selected"]==a)
    check("Bağlaç ve ortak ad",evidence([],[w("ya"),w("da"),dependent,book])["role"]=="ortak baş")
    check("Koşut bildirim",evidence([],[w("ve"),dependent,report])["role"]=="eşgüdümlü içerik")
    check("Bağlaçla kesin karar yok",answer(a,[w("ve"),dependent,report])["selected"]==a)
    check("Zaman öbeği",not evidence([],[w("sürece"),book])["support"])
    check("İlgeç",not evidence([],[w("için"),book])["support"])
    check("Adlaşma",evidence([],[w("benim"),book])["role"]=="adlaşma")
    check("Alıntı başlığı",evidence([],[w("“"),w("Deneme"),w("”")])["role"]=="alıntı")
    check("Açık alıntı",not evidence([],[w("“"),book])["support"])
    check("Bildirim kalıbı",answer(a,[w("yönünde"),noun("haberler","haber","NUMBER_PL")])["selected"]==n)
    check("Sıradan ilgi öbeği",answer(a,[w("hakkında"),book])["selected"]==a)
    check("Başka ilk yol",answer(other,[report],extra=[other])["selected"]==other)
    check("Kesik arama",not evidence([],[Word("söz",(),False),report])["support"])
    check("Noktalama",not evidence([],[w(","),report])["support"])
    check("Boş sağ",answer(a)["selected"]==a)
    check("Soru ve çekim",answer(n,[book,w("nasıl"),verb])["selected"]==a)
    check("Tek soru yetmez",answer(n,[book,w("nasıl")])["selected"]==n)
    check("Ad ve rakip türetme",answer(n,[w("renkler",key("renk","NOUN","NUMBER_PL"),
        key("renk","NOUN",("MAKE","VERB"),"TAM_AOR","AGR_3_SING",end="VERB"))])["selected"]==a)
    check("Doğrudan fiil rakibi",answer(n,[w("güler",key("gül","NOUN","NUMBER_PL"),
        key("gül","VERB","TAM_AOR","AGR_3_SING"))])["selected"]==n)
    check("Tek fiziksel yol",physical(n,a,[1],{a:[[2]]})==(a,[2],False))
    check("Belirsiz fiziksel yol",physical(n,a,[1],{a:[[2],[3]]})==(n,[1],True))
    check("Eksik fiziksel yol",physical(n,a,[1],{})==(n,[1],True))
    check("Sabit fiziksel yol",physical(n,a,[1],{a:[[1]]})==(a,[1],False))
    check("Diğer uyuşmazlık",transition(n,a,other)=="other")
    counters=metrics([dict(first=n,previous=a,broad=a,selected=n,gold=n,role="a",mode="x"),
                      dict(first=n,previous=n,broad=n,selected=a,gold=a,role="b",mode="y")])
    check("İki başlangıç",counters["base"]["gain"]==1 and counters["prior"]["gain"]==2)
    check("Boş grup",metrics([])["base"]["loss"]==0)
    return passed
