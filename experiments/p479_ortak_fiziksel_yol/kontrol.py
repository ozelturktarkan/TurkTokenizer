"""Ortak küme, çelişki ve koruma kontrolleri."""
from copy import deepcopy
from .bag import combine, projection
from .hazirla import require


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def unit(n,branch,*paths):
        return dict(package=n,position="s/1",context=["c",1],raw="örnek",branch=branch,complete=True,
                    keys=["a","b","c"],paths=list(paths))
    def error(*rows):
        try:
            combine(rows)
        except ValueError:
            return True
        return False
    a = unit(1,"K12.1","a")
    b = unit(2,"K10.2","a","b","c")
    c = unit(3,"K16.3","a","c","b")
    d = unit(4,"K17.2","b","c")
    e = unit(5,None)
    snapshot = deepcopy([a,b,c,d,e])
    one = combine([a,b])
    two = combine([c,d])
    check("Tek ortak yol",one["state"]=="tek yol" and one["common"]==["a"])
    check("Çoklu ayrım",two["state"]=="çoklu yol" and two["common"]==["b","c"])
    check("İki görev de korunur",one["branches"]==["K12.1","K10.2"])
    check("Sıra değişebilir",combine([b,a])["common"]==one["common"])
    check("Aday sırası",combine([dict(a,keys=["c","b","a"]),b])["common"]==["a"])
    check("Tekrarlı yol",combine([a,dict(b,paths=["a","a","c"])])["common"]==["a"])
    check("Daralma",one["changed"] and two["changed"])
    check("Aynı küme",not combine([a,dict(b,paths=["a"])])["changed"])
    check("Tek görev",combine([b])["state"]=="tek görev")
    check("Boş öneri",combine([e])["state"]=="öneri yok")
    check("Görevsiz üçüncü iz",combine([e,c,d])["common"]==["b","c"])
    check("Üç etkin görev",combine([a,b,c])["state"]=="ayrı tut")
    check("Farklı aile",combine([b,c])["state"]=="ayrı tut")
    check("Aynı dal",combine([a,dict(a,package=2)])["state"]=="ayrı tut")
    check("Aynı deney",combine([a,dict(b,package=1)])["state"]=="ayrı tut")
    check("Yol desteği eksik",combine([a,dict(b,paths=[])])["state"]=="kanıt eksik")
    check("Yarım arama",combine([a,dict(b,complete=False)])["state"]=="kanıt eksik")
    conflict = combine([a,dict(b,paths=["c"])])
    check("Çelişki",conflict["state"]=="çelişki" and not conflict["common"])
    check("Çelişkide silme yok",projection(a,conflict)==["a"])
    check("Ayrı görevde daralma yok",projection(b,combine([b,c]))==b["paths"])
    check("İki yönde ortak yol",projection(a,one)==projection(b,one)==["a"])
    check("Boş iz destek kazanmaz",not projection(e,one))
    check("Adres ayrımı",error(a,dict(b,position="s/2")))
    check("Yazım ayrımı",error(a,dict(b,raw="Örnek")))
    check("Cümle ayrımı",error(a,dict(b,context=["d",1])))
    check("Sıra ayrımı",error(a,dict(b,context=["c",2])))
    check("Aday uyuşmazlığı",error(a,dict(b,keys=["a","b"])))
    check("Yeni yol engeli",error(a,dict(b,paths=["d"])))
    check("Görevsiz destek",error(dict(e,paths=["c"])))
    check("Boş paket",error())
    check("Kaynak korunur",snapshot==[a,b,c,d,e] and not one["applied"] and not two["applied"])
    return passed
