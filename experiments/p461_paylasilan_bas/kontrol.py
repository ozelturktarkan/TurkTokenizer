"""Yapay örnekler yalnız BASLAT.cmd içinden çalıştırılır."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import sentence,ACC,ABL,DAT,FLAGS
from .hazirla import require


def tests():
    passed=[]
    rules=Rules()
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[t,"-"] for t in tags],end or kind],ensure_ascii=False)
    def word(surface,kind):
        return surface,[key(surface,kind)]
    def noun(surface,root,*tags):
        return surface,[key(root,"NOUN",*tags)]
    def action(surface,root,*tags):
        return surface,[key(root,"VERB",*tags,"TAM_IMP","AGR_2_PLUR")]
    def scan(seq,blocked=(),bad=None,jump=None):
        units=[dict(raw=s,address=f"U/{j}",word=bool(keys),complete=j!=bad,keys=keys,
                    group=int(j==jump))for j,(s,keys) in enumerate(seq)]
        return sentence(units,set(rules.controls)|{f"U/{j}"for j in blocked},rules)
    def one(seq,i=1,**kwargs):
        return scan(seq,**kwargs)[f"U/{i}"]
    def active(seq,**kwargs):
        return one(seq,**kwargs)["branch"]=="K18.2"
    pl="NUMBER_PL"
    poss="POSS_3_SING"
    con=word("veya","CONJ")
    both=word("ve","CONJ")
    det=word("bir","DET")
    x=word("çizim","NOUN")
    y=word("açık","ADJ")
    left=noun("resimleri","resim",pl,ACC)
    right=noun("belgeleri","belge",pl,ACC)
    left_abl=noun("resimlerden","resim",pl,ABL)
    right_abl=noun("belgelerden","belge",pl,ABL)
    obj=noun("kitabını","kitap",poss,ACC)
    src=noun("kitabından","kitap",poss,ABL)
    dat=noun("listesine","liste",poss,DAT)
    open_v=action("açın","aç")
    add_v=action("ekleyin","ekle")
    ignore=action("uyuyun","uyu")
    spur=("gülerken",[key("gül","VERB","TAM_AOR","CONV_KEN",end="ADV")])
    first=[left,con,right,open_v]
    second=[left_abl,con,right_abl,add_v]
    base=one(first)
    check("İlişki dalı",base["branch"]=="K18.2" and base["signals"]==list(FLAGS))
    check("Adaylar değişmez",not base["applied"] and base["left_keys"]==left[1] and base["right_keys"]==right[1])
    check("Ortak baş",base["action"]["position"]=="U/3" and base["action"]["keys"]==open_v[1])
    check("Belirtme",base["role"]=="belirtili_nesne" and base["case"]==ACC)
    check("Bitişik",all(base["modes"].values()))
    check("Ayrılma",active(second) and one(second)["role"]=="kaynak")
    check("Ve",active([left,both,right,open_v]))
    check("Yahut",active([left,word("yahut","CONJ"),right,open_v]))
    check("Bağlaç yolu yok",not active([left,word("veya","NOUN"),right,open_v]))
    check("Bağlaç dışı",not scan([left,word("ile","ADP"),right,open_v]))
    check("Sol komşu yok",not active([con,right,open_v],i=0))
    check("Sağ komşu yok",not active([left,con]))
    check("Yalnız hâl",one(first[:-1])["modes"]["hal"] and not active(first[:-1]))
    check("Yalın iyelik",not active([noun("resimleri","resim",pl,poss),con,right,open_v]))
    check("Hâl uyuşmazlığı",not active([left,con,right_abl,open_v]))
    two=("örnek",[left[1][0],left_abl[1][0]])
    check("İki ortak hâl",one([two,con,two,add_v])["reason"]=="hal_belirsiz")
    mix=("resimleri",left[1]+[key("resim","NOUN",pl,poss)])
    check("İyelik ve belirtme adayı",one([mix,con,right,open_v])["left_keys"]==left[1])
    check("Sıra bağımsız",one([mix,con,right,open_v])==one([(mix[0],mix[1][::-1]),con,right,open_v]))
    check("Farklı yollardan hâl toplama",not active([("a",[key("a","NOUN",poss),key("a","VERB",ACC)]),con,right,open_v]))
    check("Yanlış dış tür",not active([("a",[key("a","NOUN",ACC,end="ADJ")]),con,right,open_v]))
    check("Geçişsiz yüklem",not active([left,con,right,ignore]))
    check("Edilgen yüklem",not active([left,con,right,action("açılın","aç","VOICE_PASS")]))
    check("İlk eylem aşılamaz",not active([left,con,right,ignore,open_v]))
    check("Eylemden sonra ve",one([open_v,both,right,add_v])["reason"]=="ayri_eylem")
    check("İki ayrı eylem",not active([left,open_v,both,y,right,spur],i=2))
    check("Zarf fiil sınırı",not active([left,con,right,spur,open_v]))
    check("Ayrılma ve geçişsiz",not active([*second[:-1],ignore]))
    check("Belirleyici ve ad",active([left,con,det,x,obj,open_v]))
    check("Niteleyici",active([left,con,y,right,open_v]))
    check("Çok uzun ön alan",not active([left,con,det,y,x,obj,open_v]))
    check("Yeni bağlaç",not active([left,con,both,right,open_v]))
    check("Noktalama",not active([left,con,(",",[]),right,open_v]))
    check("Sol arama eksik",not active(first,bad=0))
    check("Sağ arama eksik",not active(first,bad=2))
    check("Baş araması eksik",not active(first,bad=3))
    check("Sol grup değişimi",not active(first,jump=0))
    check("Eylem grup değişimi",not active(first,jump=3))
    check("Ayrı adres",all(not active(first,blocked=[j]) for j in range(4)))
    derived=("okuyucusu",[key("oku","VERB","V_AGENT",poss,end="NOUN")])
    long=[left_abl,con,x,src,x,derived,dat,add_v]
    far=one(long)
    check("Yönelmeli hedef",far["modes"]["ortak"] and not far["modes"]["bitisik"])
    check("Ara öbek izi",far["action"]["gap"]==["U/4","U/5","U/6"])
    check("Yönelme yok",not active([*long[:6],add_v]))
    check("Yönelmeden sonra başka ad",not active([*second[:3],dat,x,add_v]))
    check("Dördüncü ara sözcük",not active([*long[:5],x,*long[5:]]))
    check("İkinci nesne",not active([*second[:3],right,dat,add_v]))
    check("İkinci ayrılma",not active([*second[:3],left_abl,dat,add_v]))
    check("Aradaki zarf fiil",not active([*second[:3],spur,dat,add_v]))
    check("Ara engel",not active(long,blocked=[5]))
    check("Yönelme belirtme için yetmez",not active([*first[:3],dat,open_v]))
    paired=[mix,con,det,x,obj,open_v,both,right,left_abl,con,x,src,dat,add_v]
    links=scan(paired)
    check("İki komut",links["U/1"]["action"]["position"]=="U/5" and links["U/9"]["action"]["position"]=="U/13")
    check("Çoğul ve iki hâl",links["U/1"]["echo"]==[dict(conjunction="U/9",keys=left[1])])
    check("İkinci komutun görevini koru",not links["U/6"]["branch"] and not links["U/9"]["echo"])
    check("Kök farkı",not one([*paired[:8],right_abl,*paired[9:]])["echo"])
    check("Tamlanan farkı",not one([*paired[:11],right_abl,*paired[12:]])["echo"])
    check("Komut sınırı kapalı",not one(paired,blocked=[6])["echo"])
    check("Bağlam tanığı şart değil",active(paired[:6]) and not one(paired[:6])["echo"])
    return passed
