"""Yapay birim sınamaları ve sol bağlam karşılaştırmaları. Kullanıcı koşusunda çağrılır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import decide, witnesses, CODES, PL, SG3, PL3, GEN, ACC, S, P
from .hazirla import require


def key(*tags, root="x", kind="NOUN", end=None):
    return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False,separators=(",",":"))


def unit(raw, keys, pos, group=0):
    return dict(address=pos,raw=raw,keys=list(keys),word=True,complete=True,group=group)


def slot(number):
    if number==P:
        return ("çeşitli",[key(root="çeşitli",kind="ADJ")])
    return ("tek",[key(root="tek",kind="ADJ")])


def pronoun(number):
    if number==P:
        return ("onların",[key(PL,GEN,root="o",kind="PRON")])
    return ("onun",[key(GEN,root="o",kind="PRON")])


def frame(raw, keys, left):
    return [unit(text,paths,f"Y/{i}") for i,(text,paths) in enumerate(left)] + [unit(raw,keys,"Y/hedef")]


def probes(rows):
    """Her fiziksel kümede aynı üç yapay bağlam. Kaynak veya beklenen yol karar işlevine verilmez."""
    rules = Rules()
    out = []
    for t in rows:
        for code,(n,s) in CODES.items():
            left = [pronoun(s),slot(n)]
            sample = frame(t["raw"],t["kept"],left)
            v = decide(rules, sample, 2, True, {})
            stages = v["modes"]
            out.append(dict(position=t["position"],expected=code,synthetic=True,
                            context=[u["raw"] for u in sample],noun=v["noun"],holder=v["holder"],
                            expected_key=t["paths"].get(code),branches=v["branches"],modes=stages,
                            match=v["branches"]==[code] and stages["ortak"]==[t["paths"].get(code)],
                            kept=v["kept"]==t["kept"],applied=False))
    return out


def tests():
    checks = []
    def check(name, ok):
        require(ok and name not in checks, name)
        checks.append(name)
    rules = Rules()
    a,b,c = key(PL,SG3,ACC),key(PL,PL3,ACC),key(PL3,ACC)
    full = [a,b,c]
    bare = ("oda",[key(root="oda")])
    gen = ("odanın",[key(GEN,root="oda")])
    many = ("odaların",[key(PL,GEN,root="oda")])
    adj = ("eski",[key(kind="ADJ")])
    def scan(*left, paths=full, gate=True, index=None, block=None, boundary=None, complete=True):
        units = frame("X",paths,left)
        if block is not None:
            units[block]["address"] = next(iter(rules.controls))
        if boundary is not None:
            units[boundary]["group"] = 1
        units[-1]["complete"] = complete
        return decide(rules, units, len(units)-1, gate, index or {})
    def joint(*left,**kw):
        return scan(*left,**kw)["modes"]["ortak"]
    def unchanged(*left,**kw):
        return joint(*left,**kw)==sorted(full)
    check("Kanıt yoksa üç yol", unchanged())
    check("Yalın ad sahip sayılmaz", unchanged(bare))
    check("Sıfat sahip sayılmaz", unchanged(adj))
    check("Tekil ilgi koşulu", joint(gen)==[a])
    check("Tekil ilgi bağımsız ad sayısı sağlamaz", not scan(gen)["branches"] and scan(gen)["noun"] is None)
    check("Çoğul ad tamlayanında uyumu açık tut", unchanged(many) and scan(many)["holder"]["number"]==P)
    check("Çoğul kişi iki olasılık", joint(pronoun(P))==sorted([b,c]))
    check("Çoğul hedef iki olasılık", joint(slot(P))==sorted([a,b]))
    check("Tekil hedefte sahip çıkarımı koşullu", joint(slot(S))==[c] and not scan(slot(S))["branches"])
    check("Çoğul kişi ve tekil hedef", joint(pronoun(P),slot(S))==[c])
    check("Çoğul kişi ve çoğul hedef", joint(pronoun(P),slot(P))==[b])
    check("Tekil kişi ve çoğul hedef", joint(pronoun(S),slot(P))==[a])
    check("Aynı adayda iki kanıt", all(scan(pronoun(s),slot(n))["branches"]==[code] for code,(n,s) in CODES.items()))
    check("Uygun yol yoksa ertele", not joint(gen,slot(S)) and scan(gen,slot(S))["issue"]=="uyumlu_yol_yok")
    check("İki niteleyici", unchanged(gen,slot(S),slot(P)))
    check("İç içe ilgi", unchanged(gen,many))
    check("Bir tek başına sayıyı kanıtlamaz", unchanged(("bir",[key(kind="DET")])))
    check("Sıfat ve ad rakibi", unchanged(("tek",[key(kind="ADJ"),key()])))
    check("Sayı bildirmeyen aracı aşma", unchanged(gen,adj))
    check("Farklı kişi", unchanged(("senin",[key(GEN,kind="PRON",root="sen")])))
    check("Çoğul özne", unchanged(("öğrenciler",[key(PL)])))
    check("Yüklem uyumunu alma", unchanged(("geldiler",[key("TAM_PAST","AGR_3_PLUR",kind="VERB")])))
    check("İlgi ve çoğul ilgi rakibi", unchanged(("X",[key(GEN),key(PL,GEN)])))
    check("Hâl sırası", not joint(paths=[key(ACC,PL,SG3),b,c]))
    check("İç türetim", not joint(paths=[key("ZERO_NOUN",PL,SG3,ACC),b,c]))
    check("Başka kökten tamamlama", not joint(paths=[a,b,key(PL3,ACC,root="y")]))
    check("İkinci kişi rakibini sayma", not joint(paths=[a,b,key(PL,"POSS_2_SING",ACC)]))
    check("Eksik üçlü", not joint(paths=[a,c]))
    check("Aday sırası", joint(paths=[b,c,a])==joint())
    check("Boş aday", not joint(paths=[]))
    check("Eksik arama", not joint(complete=False))
    check("Nesne çerçevesi dışında", not joint(gate=False))
    check("İlgi sınırı", unchanged(gen,boundary=0))
    check("Ayrı sol kontrol", unchanged(gen,block=0))
    check("Korunan hedef", len(rules.controls)==55 and not joint(block=-1))
    other = unit("X'den",[key(PL,SG3,"CASE_ABL")],"Z/1")
    source = [unit(*bare,"Z/0"),other]
    def index_of(pair):
        return witnesses([dict(units=pair)],rules.controls)
    index = index_of(source)
    check("İkinci metinde başka hâl", scan(bare,index=index)["modes"]["terim"]==[a])
    check("Terim varsayımı ortak ölçüme girmez", unchanged(bare,index=index))
    check("Ad sıfat rekabeti", not scan(("oda",bare[1]+adj[1]),index=index)["term"])
    check("Yakın ilgi varken terim kararı verme", not scan(gen,bare,index=index)["term"])
    check("Aynı söz dizisi", not scan(bare,index=index_of([source[0],dict(other,raw="X")]))["term"])
    check("Başka grup tanığı", not index_of([source[0],dict(other,group=1)]))
    check("Aynı hâlde tanık yok", not index_of([source[0],dict(other,keys=[a])]))
    check("P21 kümesi korunur", scan(gen)["kept"]==full and not scan(gen)["applied"])
    return checks
