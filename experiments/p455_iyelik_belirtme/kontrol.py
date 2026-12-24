"""Yapay sözleşme kontrolleri yalnız kullanıcı koşusunda çağrılır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require
from .bag import evaluate,nominal,preference


def tests():
    rules=Rules()
    passed=[]
    def check(label,ok):
        require(ok and label not in passed,label)
        passed.append(label)
    def key(*tags,root="x",pos="NOUN",end=None):
        return json.dumps([root,pos,[[tag,"-"] for tag in tags],end or pos],ensure_ascii=False,separators=(",",":"))
    pl,sg,third,acc,gen="NUMBER_PL","POSS_3_SING","POSS_3_PLUR","CASE_ACC","CASE_GEN"
    plain=key(pl,acc)
    owned=key(pl,sg,acc)
    folded=key(third,acc)
    poss=key(pl,sg)
    other=key(pl,"POSS_2_SING",acc)
    derived=key("MAKE","PART_AOR","ZERO_NOUN","POSS_2_SING",acc)
    bare=("Ad",[key(root="ad")])
    adj=("açık",[key(pos="ADJ")])
    genitor=("adın",[key(gen,root="ad")])
    common=("adı",[key(sg,"CASE_DAT",root="ad")])
    finite=("seçti",[key("TAM_PAST","AGR_3_SING",root="seç",pos="VERB")])
    inf=("seçmek",[key("INF_MAK",root="seç",pos="VERB",end="NOUN")])
    adv=("seçerken",[key("TAM_AOR","CONV_KEN",root="seç",pos="VERB",end="ADV")])
    pas=("seçildi",[key("VOICE_PASS","TAM_PAST","AGR_3_SING",root="seç",pos="VERB")])
    hem=("hem",[key(pos="CONJ")])
    de=("de",[key(pos="CONJ")])
    manner=("hızla",[key(pos="ADV")])
    abl=("listeden",[key("CASE_ABL")])
    pause=(",",[])
    pair=(hem,manner,hem,de,adj,abl,inf)
    def scan(keys=(plain,poss),before=adj,after=(finite,),*,complete=True,separate=False,pos="test/1"):
        units=[dict(address=f"Y/{i}",raw=raw,keys=list(paths),word=bool(paths),complete=True,
                    group=int(separate and i>=2)) for i,(raw,paths) in enumerate([before,("X",keys),*after])]
        units[1].update(address=pos,complete=complete)
        return evaluate(rules,units,1)
    def common_keys(*args,**kwargs):
        return scan(*args,**kwargs)["modes"]["ortak"]
    def blocked(*args,**kwargs):
        return not any(scan(*args,**kwargs)["modes"].values())
    normal=scan()
    check("Belirtme ve iyelik ayrılır",normal["modes"]["ortak"]==[plain])
    check("Yalın nesne K04.1",normal["branches"]["K04.1"]==[plain] and not normal["branches"]["K04.3"])
    check("İyelik ve belirtme aynı yolda",common_keys([owned,other],bare)==[owned])
    check("İki adayı birleştirme",not scan([plain,poss],bare)["branches"]["K04.3"])
    check("Olmayan yolu üretme",not common_keys([poss],bare))
    check("Hâl sırası",not nominal(key(acc,sg),acc))
    check("Çifte hâl",not nominal(key("CASE_DAT",acc),acc))
    check("İç türetim ayrılır",not nominal(derived,acc))
    check("İkinci kişi rakibi",not common_keys([other],genitor))
    check("Tekil tamlayan",common_keys([folded,owned],genitor)==[owned])
    check("Çoğul tamlayan",len(common_keys([folded,owned],("adların",[key(pl,gen)])))==2)
    check("İyelik açık tamlayan ister",not common_keys([owned],adj))
    check("Belirsiz sol komşu",not common_keys([plain,owned],("ikili",[key(),key(pos="ADJ")])))
    check("Yapım yolunu ilk sıradan seçme",common_keys([derived,owned],bare)==[owned])
    check("Sıra değişimi",scan([owned,derived,folded],bare)["modes"]==scan([folded,derived,owned],bare)["modes"])
    check("Çoğul tercihi ayrı",preference([owned,folded])==[owned] and len(common_keys([owned,folded],bare))==2)
    check("Başka kökü zorla eleme",len(preference([owned,key(third,acc,root="y")]))==2)
    check("Bağımsız iki dal",set(scan([plain,owned],bare)["branches"]["K04.1"])=={plain,owned} and
          scan([plain,owned],bare)["branches"]["K04.3"]==[owned])
    check("Eylem adı",common_keys(after=(inf,))==[plain])
    check("Zarf fiil",common_keys(after=(adv,))==[plain])
    check("Edilgenlik",blocked(after=(pas,)))
    check("Geçişsiz eylem",blocked(after=(("geldi",[key("TAM_PAST",pos="VERB",root="gel")]),)))
    check("Sıfat fiil",blocked(after=(("seçen",[key("PART_AN",pos="VERB",root="seç",end="ADJ")]),)))
    check("Yargı sınırı",blocked(after=(pause,finite)))
    check("Korunmuş aralık",blocked(separate=True))
    check("Fiilsiz kapsam",blocked(after=(common,)) and scan(after=(common,))["head"]["raw"]=="adı")
    linkage=scan([key(pl,sg,gen)],bare,(adj,common,inf))
    check("İlgi nesne değildir",linkage["reason"]=="ilgi_bagi" and not any(linkage["modes"].values()))
    check("İlgi başı",linkage["head"]["position"]=="Y/3")
    check("İlgi ve belirtme rakipleri",blocked([plain,key(sg,gen)],bare,(common,inf)))
    check("İlgi hâlli hedef",blocked([key(sg,gen)],bare,(finite,)))
    far=scan([owned],bare,pair)
    check("Eşgüdümlü iki ara öbek",far["modes"]["ortak"]==[owned] and len(far["bridge"])==6)
    check("Yerel koşula geri yazma",not far["modes"]["komsu"] and far["modes"]["obek"]==[owned])
    check("Tek hem yetersiz",blocked(after=(hem,manner,abl,inf)))
    check("Yeni yargı",blocked(after=(hem,finite,hem,de,abl,inf)))
    check("Başka nesne",blocked(after=(hem,manner,hem,de,("X",[plain]),abl,inf)))
    check("Ayrılma eksik",blocked(after=(hem,manner,hem,de,adj,inf)))
    check("Araya virgül",blocked(after=(hem,manner,pause,hem,de,abl,inf)))
    check("İkinci öbek edilgen",blocked(after=pair[:-1]+(pas,)))
    check("Eksik arama",blocked(complete=False))
    check("Boş liste",blocked([]))
    check("Ayrı kontroller",len(rules.controls)==55 and all(blocked(pos=p) for p in rules.controls))
    check("Kaynak yolları korunur",normal["kept"]==[plain,poss] and not normal["applied"])
    return passed
