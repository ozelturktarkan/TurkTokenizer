"""Koşuda yürütülecek karşı örnekler. TRAIN ve tasarım paydalarından ayrı."""
import json
from .bag import analyze
from .hazirla import require


def tests():
    passed=[]
    def check(name,condition):
        require(condition,name)
        passed.append(name)
    def key(root,pos,*ev,end=None):
        return json.dumps([root,pos,[[x,"-"] for x in ev],end or pos],separators=(",",":"))
    gen="CASE_GEN"
    acc="CASE_ACC"
    p2,p3="POSS_2_SING","POSS_3_SING"
    s=key("sen","PRON",gen)
    o=key("o","PRON",gen)
    g=key("x","NOUN",gen)
    name=key("x","PROPN",gen)
    y=key("z","NOUN",p2,acc)
    z=key("z","NOUN",p3,acc)
    first=key("x","NOUN",p2)
    nested=key("x","NOUN",p2,gen)
    rival=key("x","NOUN",p3,gen)
    adj=key("n","ADJ")
    conj=key("b","CONJ")
    post=key("p","ADP")
    verb=key("v","VERB","TAM_PAST","AGR_3_SING")
    obj=key("n","NOUN",acc)
    def paths(*args):
        return analyze(args)["modes"]
    check("Eksik aday",not analyze([[s],[]])["ready"])
    check("İkinci kişi",paths([s],[y,z])["context"]==[[0,1,s,y]])
    check("Üçüncü kişi",paths([o],[y,z])["context"]==[[0,1,o,z]])
    check("Kişi uyuşmazlığı",not paths([s],[z])["person"])
    check("Ad rakibi ayrı",[0,1,g,z] in paths([s,g],[y,z])["person"])
    check("Özel ad",[0,1,name,z] in paths([name],[y,z])["joint"])
    check("İç sıfat",[0,2,s,y] in paths([s],[adj],[y])["joint"])
    check("Sınır",not paths([s],[conj],[y])["scope"])
    q=paths([s],[conj],[o],[y,z])
    check("Kişi tek başına yanıltır",[0,3,s,y] in q["person"])
    check("Rakip öbek",[0,3,s,y] not in q["owner"])
    check("İkinci bağ korunur",[2,3,o,z] in q["joint"])
    q=paths([s],[first],[o],[y,z])
    check("Önceki baş korunur",[0,1,s,first] in q["joint"])
    check("İki ayrı öbek",len(q["joint"])==2)
    check("Özel ad rakibi",[0,2,s,y] not in paths([s],[name],[y,z])["owner"])
    check("Uygun olmayan sahip engel olmaz",[0,2,s,y] in paths([s],[o],[y])["owner"])
    check("Salt ad olasılığı engel olmaz",[0,2,s,y] in paths([s],[adj,g],[y,z])["owner"])
    q=paths([s],[nested,rival],[y,z])
    check("Zincir birinci uç",[0,1,s,nested] in q["joint"])
    check("Zincir ikinci uç",[1,2,nested,z] in q["joint"])
    check("Zincir aynı okuma",[1,2,rival,z] not in q["joint"])
    check("Uzak rakip bekler",[0,2,s,y] not in q["owner"])
    q=paths([s],[first,post],[obj],[verb])
    check("İlgeç tanığı",[0,1,s,first] in q["joint"] and not q["context"])
    check("İlgeç tek başına yeterli olmaz",bool(paths([s],[first,post],[adj])["context"]))
    check("İlgeç adayı yok",bool(paths([s],[first],[obj],[verb])["context"]))
    check("Çekimli fiil tanığı yok",bool(paths([s],[first,post],[obj],[adj])["context"]))
    check("İç iyelik taşınmaz",not paths([s],[key("x","NOUN",p2,"REL_KI","ZERO_NOUN")])["person"])
    check("Etiketsiz sıfat-fiil",bool(paths([s],[key("ben","PRON",acc)],
          [key("v","VERB","PART_DIK",p2,end="ADJ")],[key("r","NOUN")])["scope"]))
    return passed
