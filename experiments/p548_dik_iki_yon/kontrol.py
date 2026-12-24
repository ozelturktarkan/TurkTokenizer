"""Kullanıcı başlattığında çalışacak yapay çiftler ve geçiş denetimleri."""
from .bag import Word,path,pairs,pair_for,signal,consider,physical,side
from .hazirla import require
from .olcum import transition,breakdown
from .tarama import rank
from .etiket import review_type
import json


def checks():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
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
    check("Puan eşitliği",rank(["a","b"],[1.,1.])==0)
    check("Yüksek puan",rank(["a","b"],[-1.,0.])==1)
    book=w("kitabı",key("kitap","NOUN","CASE_ACC"))
    books=w("kitaplar",key("kitap","NOUN","NUMBER_PL"))
    bare=w("kitap",key("kitap","NOUN"))
    verb=w("çıktı",key("çık","VERB","TAM_PAST","AGR_3_SING"))
    ev=signal([book])
    pred=signal([w("ortaya"),verb])
    check("Ad başı",ev["support"]=="ADJ")
    check("Ad yönü",consider(n,pool,ev)==a)
    check("Sıfat-fiil yönü",consider(a,pool,pred)==n)
    check("Üçüncü seçimi zorlama",consider(other,pool,ev)==other)
    check("Destek yoksa aynı",consider(n,pool,signal([bare]))==n)
    check("Ad ve zaman",signal([w("zaman"),books])["group"]=="time")
    check("İlişki",signal([w("konusunda"),book])["group"]=="relation")
    check("İç sözcük",signal([w("bir"),books])["distance"]==2)
    check("Çoğul baş",signal([books])["support"]=="ADJ")
    check("Belirsiz yüklem",not signal([w("ortaya"),book])["support"])
    check("İki ayrı yol tek çekim olamaz",not signal([w("ortaya"),w("çıktı",key("çık","VERB","TAM_PAST"),key("ol","VERB","AGR_3_SING"))])["support"])
    check("Virgül",not signal([w(","),book])["support"])
    check("Bağlaç",not signal([w("ve"),book])["support"])
    check("Yarım arama",not signal([Word("kitabı",book.paths,False)])["support"])
    check("Boş sağ",not signal([])["support"])
    check("Tek dizi",physical(n,a,[1],{a:[[2]]})==(a,[2],False))
    check("Birden çok dizi",physical(n,a,[1],{a:[[1],[2]]})==(n,[1],True))
    check("Aynı token farklı tür",physical(n,a,[1],{a:[[1]]})==(a,[1],False))
    check("Kayıp",transition(n,a,n)=="loss")
    check("Kazanım",transition(a,n,n)=="gain")
    check("Diğer uyuşmazlık",transition(a,n,other)=="other")
    check("Yakın etiket kanıtı",review_type("modifier","NOUN",True)=="mixed")
    check("Zaman öbeği",review_type("time","ADP",False)=="time")
    check("Sağ baş sorunu",review_type("weak_head","ADV",False)=="head_type")
    check("Niteleme incelemesi",review_type("modifier","NOUN",False)=="relative")
    check("Boş fırsat",breakdown([])["ADJ"]["opportunity"]==0)
    def rec(j,k,g):
        return dict(document="x",initial_type=side(j,pool[0]),reference_type=side(g,pool[0]),
                    both=True,pairs=1,result=transition(j,k,g),signal="test")
    test=breakdown([rec(n,a,a),rec(a,n,a),rec(other,other,n)])
    check("Çift dışı adres ayrı",test["all"]["first_outside"]==1)
    check("Yönlere göre sayım",test["NOUN"]["opportunity"]==1 and test["ADJ"]["loss"]==1)
    check("Net ve payda",test["pairs"]["net"]==0 and test["all"]["n"]==3)
    return passed
