"""Deney başladığında yalnız yapay anahtarlarla çalışan denetimler."""
from collections import Counter
from .bag import CLASH, CONFIGS, affected, cycle, index_inputs, route
from .olcum import score
from .hazirla import require


def tests():
    passed = []
    def check(name,condition):
        require(condition and name not in passed,name)
        passed.append(name)
    def item(local="",joint="",ortak=(),yol=(),allowed=()):
        return dict(local=local,joint=joint,ortak=list(ortak),yol=list(yol),allowed=list(allowed))
    x,y,z = "ad-2","ad-3","zarf"
    empty = item()
    old = item(z,z)
    new = item("",z)
    clash = item("",z,(x,),(x,y),(x,))
    mixed = item("",y,(x,y),(y,),(y,))
    hold = item("",z,allowed=(x,))
    paths = item(ortak=(x,y),yol=(x,y,z))
    only = item(allowed=(y,))
    deny = item(z,z,CLASH,CLASH)
    check("Altı koşul",list(CONFIGS)==list("ABCDEF"))
    check("Seyrek kayıtta sessizlik",all(route(None,k)==() for k in CONFIGS))
    check("Boş kanıt",all(not route(empty,k) for k in CONFIGS))
    check("Kişi tek başına tam yol üretmez",all(not route(only,k) for k in CONFIGS))
    check("Tek zarf",all(route(old,k)==(z,) for k in CONFIGS))
    check("Yerel karşılaştırma",not route(new,"A"))
    check("Yeni öbek kanıtı",route(new,"B")==route(new,"C")== (z,))
    check("Kişi uyarısı",route(hold,"B")== (z,) and route(hold,"C")==CLASH)
    check("Bağdaşmayan dallar",route(clash,"D")==CLASH)
    check("Eşleşen tam yol",route(mixed,"D")==route(mixed,"E")== (y,))
    check("Kişi filtresi",route(mixed,"F")== (y,))
    check("Çoklu öneri",route(paths,"D")== (x,y))
    check("Gevşek yol",route(paths,"E")== (x,y,z))
    check("Eski çelişki",route(deny,"D")==route(deny,"E")==CLASH)
    check("Çelişki ayrı tutulur",route(deny,"A")== (z,))
    rows = [None,empty,old,new,clash,mixed,hold,paths,only,deny]
    idx = index_inputs(rows)
    check("Girdi değişmedi",not affected(idx,"A","A"))
    check("Yalnız öbek etkisi",affected(idx,"A","B")==[3,4,5,6])
    check("Kişi kapsamı",affected(idx,"B","C")==[4,5,6])
    check("Ortak dal kapsamı",affected(idx,"C","D")==[4,5,7,9])
    check("Tüm geçişlerde etki alanı",all(route(row,a)==route(row,b) or i in affected(idx,a,b)
          for a in CONFIGS for b in CONFIGS for i,row in enumerate(rows)))
    summary = cycle(rows)
    check("Geri dönüş",summary["rollback"] and summary["steps"][-1]["end"]=="A")
    check("Konum eşitliği",all(not s["different"] and s["changed"]<=s["revisit"] for s in summary["steps"]))
    check("Sabit kanıt",all(r["results"][k]==route(r,k) for r in rows if r for k in CONFIGS))
    check("Sessiz döngü",all(not s["revisit"] for s in cycle([None,empty])["steps"]))
    def example(paths,status="multiple",selector="match"):
        c = Counter()
        score(c,paths,dict(status=status,gold_key=y,selector=selector))
        return c
    check("Tek doğru",example([y])["single_hit"]==1)
    check("Tek yanlış",example([x])["wrong_single"]==1)
    check("Eski doğru riskte",example([x])["harmed"]==1)
    check("Eski farklı seçim",example([y],selector="different")["corrected"]==1)
    check("Çoklu isabet tek doğru sayılmaz",example([x,y])["hit"] and not example([x,y])["single_hit"])
    check("Eksik aday seçici hatası sayılmaz",example([x],"path_gap")["gap"] and not example([x],"root_gap")["wrong_single"])
    check("Etiketsiz kayıt",example([x],"unknown")["outside"] and not example([x],"unknown")["harmed"])
    check("Çelişki seçim üretmez",example(CLASH)=={"conflict":1})
    check("Sessizlik doğruluk sayılmaz",example([])=={"silent":1})
    return passed
