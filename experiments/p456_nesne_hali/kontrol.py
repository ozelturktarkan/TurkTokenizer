"""Yalnız kullanıcının başlattığı koşuda yürütülen yapay karşılaştırmalar."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require
from .bag import evaluate, shape


def tests():
    rules = Rules()
    passed = []
    def check(name, ok):
        require(ok and name not in passed, name)
        passed.append(name)
    def key(*tags, root="x", kind="NOUN", end=None):
        return json.dumps([root, kind, [[t,"-"] for t in tags], end or kind],
                          ensure_ascii=False, separators=(",",":"))
    def verb(root, *tags, end="VERB"):
        return key(*tags, root=root, kind="VERB", end=end)
    acc, sg, pl, gen = "CASE_ACC", "POSS_3_SING", "NUMBER_PL", "CASE_GEN"
    plain, free, owned = key(acc), key(sg), key(sg,acc)
    other, plural = key("POSS_2_SING",acc), key("POSS_2_PLUR",acc)
    num = key(pl,sg,acc)
    folded = key("POSS_3_PLUR",acc)
    article = ("bir",[key(kind="DET")])
    noun = ("kitap",[key(root="kitap")])
    adj = ("eski",[key(kind="ADJ")])
    two = ("açık",[key(),key(kind="ADJ")])
    restrict = ("sadece",[key(root="sadece",kind="ADV")])
    possessor = ("evin",[key(gen)])
    finite = ("seçti",[verb("seç","TAM_PAST","AGR_3_SING")])
    passive = ("seçildi",[verb("seç","VOICE_PASS","TAM_PAST","AGR_3_SING")])
    inf = ("aramak",[verb("ara","INF_MAK",end="NOUN")])
    converb = ("yazarken",[verb("yaz","TAM_AOR","CONV_KEN",end="ADV")])
    pause = (",",[])
    def scan(keys=(plain,free), left=(adj,), right=(finite,), *, pos="s/0", boundary=None,
             complete=True, shield=None):
        units = []
        for offset, (raw, paths) in enumerate((*left, ("X",keys), *right), -len(left)):
            address = pos if offset==0 else f"s/{offset}"
            if offset==shield:
                address = next(iter(rules.controls))
            units.append(dict(address=address, raw=raw, keys=list(paths), word=raw!=",",
                              group=int(offset==boundary), complete=complete if offset==0 else True))
        return evaluate(rules, units, len(left))
    def chosen(*args, **kw):
        return scan(*args, **kw)["selected"]
    basic = scan()
    check("Belirtme", basic["selected"]==[plain] and basic["branches"]["K04.1"]==[plain])
    check("Hâlsiz baş kanıtı yok", not basic["branches"]["K04.2"])
    compound = scan(left=(article,noun), right=(inf,))
    check("Hâlsiz nesne", compound["role"]=="nesne_adayi" and compound["selected"]==[free])
    check("K04.2 bağımsız", compound["branches"]=={"K04.1":[],"K04.2":[free],"K04.3":[]})
    check("Hâlsiz baş için belirtme rakibi şart değil", chosen([free],(article,noun))==[free])
    check("Tek başına bir", not chosen(left=(article,)))
    check("Niteleyici ad zorlanmaz", chosen(left=(article,adj))==[plain])
    check("Eylem tek başına yetmez", not chosen(left=()))
    check("Eksik belirleyici", not chosen(left=(noun,)))
    check("Ayrı öbek", not chosen(left=(article,noun),boundary=-2))
    check("Korunan tamlayan", not chosen(left=(article,noun),shield=-1))
    check("Sahte belirleyici", not chosen(left=(("bir",[key(kind="NUM")]),noun)))
    check("Açık dış hâl", chosen([other,owned],(article,noun))==[owned])
    check("Aynı yolda iki işaret", scan([owned,other],(noun,))["branches"]==
          {"K04.1":[owned],"K04.2":[],"K04.3":[owned]})
    check("Dış hâl sırası", not shape(key(acc,sg)) and not shape(key("CASE_DAT",acc)))
    check("İç türetimi seçme", not shape(key("MAKE","ZERO_NOUN",sg,acc)))
    check("İyelikte kişi", not chosen([other],(possessor,)))
    check("Açık tekil tamlayan", chosen([num,folded],(possessor,))==[num])
    check("Belirsiz ad sıfat", not chosen([plain,owned],(two,)))
    check("Sıfat rakibini kaydet", scan([owned],(two,))["left_alt"]["keys"]==two[1][1:])
    check("İkinci çoğul kişi", chosen([plural],())==[plural])
    check("Farklı kişi varsa dur", not chosen([plural,other],()))
    check("Adayların tümünde kişi", not chosen([plural,key("CASE_LOC")],()))
    check("Uzak sıfat", chosen([owned,other],(possessor,adj,article))==[owned])
    check("Uzak odak", chosen([owned,other],(possessor,restrict,article))==[owned])
    check("Ayrı üretim sınırı", not chosen([owned,other],(possessor,pause,article)))
    check("Ara nesneyi aşma", not chosen([owned,other],(possessor,("X",[plain]),article)))
    check("Aradaki fiili aşma", not chosen([owned,other],(possessor,finite,article)))
    check("Uzak kontrol engeli", not chosen([owned],(possessor,adj,article),shield=-2))
    inner = ("adı",[free,plain])
    check("İç içe tamlama", chosen([owned,other],(noun,inner))==[owned])
    check("İç tamlayansız", not chosen([owned,other],(inner,)))
    check("İlgi ve baş", scan([key(sg,gen)],(noun,),(adj,article,("X",[owned]),inf))["reason"]=="ilgi_bagi")
    check("Edilgen eylem", not chosen(right=(passive,)))
    check("Geçişsiz eylem", not chosen(right=(("geldi",[verb("gel","TAM_PAST")]),)))
    check("İki yargı", scan(left=(),right=(converb,adj,("X",[plain]),finite))["relation"]=="iki_yargi")
    check("Yargı sıçraması yok", not chosen(left=(),right=(converb,pause,("X",[plain]),finite)))
    vn = verb("oku","VN_MA",end="NOUN")
    imp = verb("oku","POLARITY_NEG","TAM_IMP","AGR_2_SING")
    both = ("okuma",[imp,vn])
    check("Eylem adı başı", scan(right=(both,("X",[owned])))["action"]["keys"]==[vn])
    check("Eylem adı nesnesi", chosen(left=(),right=(both,("X",[owned])))==[plain])
    check("Olumsuz emir", scan(right=(both,pause))["action"]["keys"]==[imp])
    check("Belirsiz emir", not chosen(right=(both,noun)))
    check("Eylem adında baş eksik", not chosen(right=(("okuma",[vn]),)))
    finite1 = verb("kapat","TAM_AOR","AGR_3_SING")
    finite2 = verb("kapa","VOICE_CAUS","TAM_AOR","AGR_3_SING")
    other1 = verb("kapa","VOICE_CAUS","TAM_PAST","AGR_3_SING")
    other2 = verb("ara","VOICE_CAUS","TAM_AOR","AGR_3_SING")
    rivals = ("kapatır",[finite1,finite2,other1,other2])
    check("Ettirgen ve yalın kök", scan(right=(rivals,))["action"]["keys"]==sorted([finite1,finite2]))
    check("Tek başına ettirgen", not chosen(right=(("X",[finite2]),)))
    check("Noktalama", not chosen(right=(pause,finite)))
    check("Sağ grup", not chosen(boundary=1))
    check("Sağ kontrol", not chosen(shield=1))
    check("Eksik arama", not chosen(complete=False))
    check("Boş aday", not chosen([]))
    check("Kontrol grupları", len(rules.controls)==55 and all(not chosen(pos=k) for k in rules.controls))
    check("Aday sırası", chosen([folded,num],(noun,))==chosen([num,folded],(noun,))==sorted([folded,num]))
    check("Adaylar korunur", basic["kept"]==[plain,free] and not basic["applied"])
    return passed
