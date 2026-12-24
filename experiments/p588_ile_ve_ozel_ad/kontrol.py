"""Başlatıcı üzerinden P587 gerileme sınamaları ve yeni karşıt bağlamlar."""
from experiments.p563_uc_sistem_dev_web.hazirla import pack
from experiments.p587_dort_grup.kontrol import tests as previous
from .hazirla import ARMS, require
from .kural import Word, decide, PL, P3, LOC, PASS


def tests():
    done = ["P587 · "+x for x in previous()]

    def check(name,ok):
        require(ok and name not in done,name)
        done.append(name)

    def w(raw,pos,*tags,root=None,end=None):
        key = pack([root or raw,pos,[[tag,"-"] for tag in tags],end or pos])
        return Word(raw,key)

    conj,adp = w("ile","CONJ"),w("ile","ADP")
    paths = {conj.key:[[1]],adp.key:[[2]]}
    between = w("arasında","NOUN",P3,LOC,root="ara")
    rel = w("arasındaki","NOUN",P3,LOC,"REL_KI_ADJ",root="ara",end="ADJ")
    first = w("Güller","NOUN",PL,root="gül")
    second = w("Cem","NOUN")
    morning,evening = w("sabah","NOUN"),w("akşam","NOUN")
    plural = w("günler","NOUN",PL)
    plural2 = w("aylar","NOUN",PL)
    poss = w("başı","NOUN",P3)
    passive = w("verilen","VERB",PASS,"PART_AN",end="ADJ")

    def vote(l=first,r=second,s=between,hl=True,hr=False,now=conj,old=adp,
             pool=paths,ids=(2,),locked=False):
        return decide(now,old,[l],[r,s],hl,hr,pool,list(ids),locked)

    def picked(*args,**kwargs):
        d = vote(*args,**kwargs)["decisions"]
        return tuple(k for k in ARMS if d[k]["arms"])

    check("Türkçe büyük İ",Word("İLE").form=="ile" and Word("ILE").form!="ile")
    check("Solda büyük harfli çoğul ipucu",picked()==ARMS)
    check("Sağda büyük harfli çoğul ipucu",picked(second,first,hl=False,hr=True)==ARMS)
    check("Özel ad eşliği",picked(r=w("cem","PROPN"))==ARMS)
    check("İlgi ekli aralık",picked(s=rel)==ARMS)
    check("Kabul edilmiş komşu",not picked(hl=False))
    check("İki yalın ad",not picked(morning,evening,hr=True))
    check("İki çoğul ad",not picked(plural,plural2))
    check("Başlıkta iki çoğul ad",not picked(first,w("Laleler","NOUN",PL,root="lale")))
    check("İki iyelikli ad",not picked(poss,w("sonu","NOUN",P3)))
    check("Tek büyük harf",picked(first,evening)==("denge",))
    check("Büyük harf ve yalın ad",not picked(w("Bahar","NOUN"),second))
    check("Yalın ve çoğul",picked(plural,evening)==("denge",))
    check("Yalın ve iyelikli",picked(poss,evening)==("denge",))
    check("Farklı iyelik kişisi",picked(poss,w("sonun","NOUN","POSS_2_SING"))==("denge",))
    check("Aralık başı adayının yokluğu",picked(morning,evening,Word("arasında"))==("denge",))
    check("Aralık yok",not picked(s=Word("sonra")))
    check("Eksik sol ad",not picked(l=Word()))
    check("Eksik sağ ad",not picked(r=Word()))
    check("Sınır",not picked(r=Word(",")))
    check("Edilgen sıfat-fiil",vote(r=passive)["passive"] and not picked(r=passive))
    check("Aynı ilgeç",not picked(now=adp))
    check("Önceden bağlaç",not picked(old=conj))
    check("Adın yönelmesi",not picked(old=w("ile","NOUN","CASE_DAT",root="il")))
    check("Önceki müdahale",not picked(locked=True))
    check("Önceki yol eksik",not picked(pool={conj.key:[[1]]}))
    check("Bağlaç yolu eksik",not picked(pool={adp.key:[[2]]}))
    check("Kimlik boş",not picked(ids=()))
    check("Önceki kimlik farklı",not picked(ids=(3,)))
    check("Çoklu yol",not picked(pool={conj.key:[[1]],adp.key:[[2],[3]]}))
    check("Ortak kimlik",not picked(pool={conj.key:[[2]],adp.key:[[2]]}))
    check("Üçüncü aday aynı kimlikte",not picked(pool={**paths,"other":[[2]]}))
    check("Sıra bağımsız",vote()==vote(pool=dict(reversed(list(paths.items())))))
    check("Geri dönüş yalnız eski yola",all(z["ids"]==[2] and z["alt"]==adp.key
                                            for z in vote()["decisions"].values()))
    return done
