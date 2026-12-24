"""Yalnız kullanıcı koşusundaki yapay denetimler."""
import json
from .hazirla import require
from .bag import inspect,check_link,compare,merge,pair_support,fits


def tests():
    done=[]
    def check(label,test):
        require(test and label not in done,label)
        done.append(label)
    def k(*tags,root="dosya"):
        return json.dumps([root,"NOUN",[[t,"-"] for t in tags],"NOUN"])
    a,b,c,d=(k("CASE_GEN"),k("NUMBER_PL","CASE_GEN"),k("POSS_3_SING"),k("POSS_3_PLUR"))
    specs={"K03.1":{"has":["CASE_GEN"]},"K03.2":{"any":["POSS_3_PLUR","POSS_3_SING"]},
           "K05.4":{"seq":["NUMBER_PL","CASE_GEN"]},"K18.1":{}}
    def see(keys,bs,role="aday",links=()):
        return inspect(dict(keys=keys,branches=bs,role=role,links=links),specs)
    check("İlgi eki",fits(a,specs["K03.1"]))
    check("Ek sırası",not fits(k("CASE_GEN","NUMBER_PL"),specs["K05.4"]))
    check("Çoğul ve ilgi",fits(b,specs["K05.4"]))
    check("Çoğul eksik",not fits(a,specs["K05.4"]))
    check("İlişki süzmez",not fits(a,{}))
    check("Tek yol",see([a,b],{"K03.1":[b]})["paths"]==[b])
    check("İki yol",see([a,b],{"K03.1":[b,a]})["state"]=="çoklu")
    check("Tekrarlı yol",see([a],{"K03.1":[a,a]})["paths"]==[a])
    check("Eksik kayıt",see([a],{"K03.1":[b]})["state"]=="incele")
    check("Geçersiz biçim",see([a],{"K03.2":[a]})["state"]=="incele")
    check("Kısmi geçerlik",not see([a,b],{"K05.4":[a,b]})["paths"])
    check("Boş öneri",see([],{"K03.1":[]})["state"]=="önerisiz")
    check("Yalnız bağ",see([],{"K18.1":[]},"ilişki",["y"])["state"]=="ilişki")
    check("Bağ yok",see([],{"K18.1":[]},"ilişki")["state"]=="bağ yok")
    check("Alternatifler",set(see([a,c],{"K03.1":[a],"K03.2":[c]},"alternatif")["paths"])=={a,c})
    def row(paths,raw="x",state="tek"):
        return dict(paths=paths,raw=raw,state=state)
    check("Erteleme veto değil",merge([row([a]),row([])])==("tek kayıt",[a]))
    check("Eşdeğer kümeler",merge([row([a,b]),row([b,a])])[0]=="aynı")
    check("Ortak yol",merge([row([a,b]),row([b])])==("daralma",[b]))
    check("Ayrık yollar",merge([row([a]),row([b])])==("çelişki",[]))
    check("Farklı yazım",merge([row([a]),row([a],"y")])==("yazım ayrışması",[]))
    check("İz karantinası",merge([row([a]),row([],state="incele")])[1]==[])
    check("Boş kümeler",merge([row([]),row([])])[0]=="yol yok")
    check("Küme eşit",compare([a,b],[b,a])=="aynı")
    check("Kesişim",compare([a,b],[b,c])=="ortak")
    check("Ters öneri",compare([a],[b])=="ayrık")
    check("İki erteleme",compare([],[])=="karşılaştırılamaz")
    pairs=[[a,c],[b,d]]
    pr=check_link({"pairs":pairs+[[c,a]]},specs)
    check("Çift ucu",pr["valid"]==pairs)
    check("Biçim tanığı",pr["plural"]==[[b,d]])
    check("Bozuk çift sayısı",pr["unmatched"]==1)
    check("Aynı çift",pair_support(pairs,[a],[c]) is True)
    check("Farklı çiftleri birleştirme",pair_support(pairs,[a],[d]) is False)
    check("Sol boş",pair_support(pairs,[],[d]) is True)
    check("Sağ boş",pair_support(pairs,[b],[]) is True)
    check("İki boş uç",pair_support(pairs,[],[]) is None)
    check("Çift yok",pair_support([],[a],[c]) is None)
    return done
