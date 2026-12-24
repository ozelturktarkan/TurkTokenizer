"""Yalnız kullanıcının başlattığı koşuda çalışır."""
from experiments.p510_kok_siniri_cekim.bag import key
from .bag import SECOND,THIRD,GEN,MODES,bare_adverbs,pair_shape,owner,finite,following,facts,witnesses,decide
from .olcum import measure,effect,cell
from .izler import fold
from .hazirla import require


def tests():
    checks=[]
    def check(name,ok):
        require(ok and name not in checks,name)
        checks.append(name)
    def form(root,*events,start="NOUN",end="NOUN"):
        return key([root,start,[[v,"-"] for v in events],end])
    def pair(case):
        return [form("yol",p,case) for p in (SECOND,THIRD)]
    def fails(fn):
        try:
            fn()
        except ValueError:
            return True
        return False
    adv=form("x",start="ADV",end="ADV")
    conv=form("gel","CONV_IP",start="VERB",end="ADV")
    adj=form("x",start="ADJ",end="ADJ")
    noun=form("yol")
    abl=pair("CASE_ABL")
    equ=pair("CASE_EQU")
    loc=pair("CASE_LOC")
    gen=form("ad",GEN)
    pron=form("kişi",GEN,start="PRON",end="PRON")
    event=form("gel","VN_MA",THIRD,GEN,start="VERB")
    future=form("gel","PART_FUT",THIRD,GEN,start="VERB")
    pred=form("git","TAM_PAST","AGR_3_SING",start="VERB",end="VERB")
    cop=form("ev","COP_GENERAL","AGR_3_SING",end="VERB")
    imp=form("git","TAM_IMP","AGR_2_SING",start="VERB",end="VERB")
    check("Türkçe harfler",fold("IŞIK İZ")=="ışık iz")
    check("Sol komşu tablo kaçışı",cell("-")=="'-" and cell("okul")=="okul")
    check("Tek eksiz zarf",bare_adverbs([adv,adv,adj,conv])==[adv])
    check("Ulaç farklı",not bare_adverbs([conv]))
    check("Sıfat farklı",not bare_adverbs([adj]))
    check("Ayrılma çifti",pair_shape([abl],abl+[adv])==(["CASE_ABL"],[]))
    check("Ek hâl ayrımı",len(pair_shape([abl,loc],abl+loc)[0])==2)
    check("İyeliksiz ad",pair_shape([abl],abl+[noun])[1]==[noun])
    check("Yarım çift",fails(lambda:pair_shape([abl],abl[:1])))
    check("Kişi sırası",fails(lambda:pair_shape([abl[::-1]],abl)))
    check("Çift yok",fails(lambda:pair_shape([],[])))
    wrong=form("kent",THIRD,"CASE_ABL")
    check("Kök karışmaz",fails(lambda:pair_shape([[abl[0],wrong]],abl+[wrong])))
    check("Hâl karışmaz",fails(lambda:pair_shape([[abl[0],loc[1]]],abl+loc)))
    deep=[form("yol",THIRD,p,"CASE_LOC") for p in (SECOND,THIRD)]
    check("İç içe iyelik",fails(lambda:pair_shape([deep],deep)))
    check("Tamlayan yok",not owner([])["event"] and not owner([])["genitive"])
    check("Ad tamlayan",owner([gen])["genitive"]==[gen] and not owner([gen])["event"])
    check("Zamir rakibi",owner([gen,pron])["pronoun"])
    check("Eylem adı",owner([event])["event"])
    check("Ortak eylem",owner([event,future])["event"])
    check("Ad ve eylem",not owner([gen,future])["event"])
    check("Dış ilgi zorunlu",not owner([form("gel","VN_MA",GEN,"REL_KI_ADJ")])["event"])
    check("Çekimli fiil",finite(pred))
    check("Ek fiil",finite(cop))
    check("Emir tek başına yetmez",not finite(imp))
    check("Ad yüklem adayı değil",not finite(noun))
    check("İç zaman yetmez",not finite(form("x","TAM_PAST","PART_DIK",end="VERB")))
    lex={"x":abl+[adv],"y":equ+[adv],"z":loc+[adv],"a":[event],"p":[pron],"v":[pred],"q":[imp],"n":[noun]}
    def right(*words):
        return following(["x",*words],0,lex)
    check("Yakın yüklem",right("v")["offset"]==1)
    check("Bir virgül",right(",","n","v")["offset"]==3 and right(",","n","v")["comma"])
    check("İki virgül",not right(",","n",",","v")["offset"])
    check("Nokta",not right(".","v")["content"])
    check("Noktalı virgül",not right("n",";","v")["offset"])
    check("Yalnız emir",not right("q")["offset"] and right("q")["content"])
    check("Pencere içinde",right(*(["n"]*19+["v"]))["offset"]==20)
    check("Pencere dışında",not right(*(["n"]*20+["v"]))["offset"])
    check("Sağ boş",not right()["content"])
    x=facts(["a","x","n"],1,lex,[abl])
    y=facts(["y","v"],0,lex,[equ])
    z=facts(["z","v"],0,lex,[loc])
    check("Zarf olmadan öneri yok",fails(lambda:facts(["n"],0,lex,[loc])))
    check("Tamlanan dayanağı",x["left"]=="a" and x["event"] and not x["initial"])
    check("Cümle başı",z["initial"] and not z["left"])
    def item(name,document,sig,**kw):
        return dict(dict(address=name,document=document,signature=sig,initial=False,comma=False,
                         form="x",offset=2,usable=True),**kw)
    t=item("t","0","D")
    h=item("h","1","E",initial=True)
    c=item("c","2","F",comma=True)
    check("İki belge",witnesses(t,[h,c])==("h","c"))
    check("Tanık sırası",witnesses(t,[c,h])==("h","c"))
    check("Aynı belge",witnesses(t,[dict(h,document="0")])==("",""))
    check("Metin tekrarı",witnesses(t,[dict(h,signature="D")])==("",""))
    check("Bir tanık iki sayılmaz",witnesses(t,[dict(h,comma=True)])==("h",""))
    check("Tanıklar aynı belge",witnesses(t,[h,dict(c,document="1")])==("h",""))
    check("Tanıklar aynı içerik",witnesses(t,[h,dict(c,signature="E")])==("h",""))
    check("Yalnız virgül",witnesses(t,[c])==("",""))
    check("Başka yazım",witnesses(t,[dict(h,form="b")])==("",""))
    check("Yüklemsiz tanık",witnesses(t,[dict(h,offset=0)])==("",""))
    check("Dışlanan belge parçası",witnesses(t,[dict(h,usable=False)])==("",""))
    check("Alternatif tanık",witnesses(t,[dict(h,document="2"),h,c])==("h","c"))
    def pick(f,old=THIRD,a="",b=""):
        return decide(f,old,a,b)
    check("Eylem adı ayrılma",all(pick(x)[m] for m in MODES))
    check("Eylem sağ bağlam gerektirir",not pick(dict(x,content=False))["joint"])
    check("Eşitlik yüklem",pick(y)["local"])
    check("Eşitlik yalnız",not pick(dict(y,offset=0))["joint"])
    check("Tanıksız bulunma",pick(z)["person"]==THIRD and not pick(z)["proposal"])
    check("Tek belge geniş",pick(z,a="h")["wide"] and not pick(z,a="h")["joint"])
    check("İki belgede ortak",pick(z,a="h",b="c")["joint"] and not pick(z,a="h",b="c")["local"])
    check("İkinci kişi korunur",pick(x,SECOND,"h","c")["person"]==SECOND)
    check("Zamir engeli",not pick(dict(x,pronoun=True),a="h",b="c")["wide"])
    check("Başka ad engeli",not pick(dict(x,rivals=[noun]),a="h",b="c")["joint"])
    check("İki hâl engeli",not pick(dict(x,cases=["CASE_ABL","CASE_DAT"]))["joint"])
    check("Yüklem de virgül de yok",not pick(dict(z,offset=0),a="h",b="c")["wide"])
    check("Virgül ve iki belge",pick(dict(z,offset=0,comma=True),a="h",b="c")["joint"])
    check("Özgün anahtar",pick(x)["proposal"]==adv and pick(x)["person"]=="")
    check("Ertelemeden zarf",pick(x,"")["proposal"]==adv)
    check("Yeni iyelik yok",not pick(z,"")["person"])
    check("Eksik tanık sırası",fails(lambda:pick(z,b="c")))
    check("Bilinmeyen kişi",fails(lambda:pick(x,"başka")))
    def sample(g,k,active=True):
        return dict(group=g,kind=k,joint=active,reference=THIRD if k=="iyelik" else "",selector="match")
    rows=[sample("uyum","iyelik"),sample("uyum","iyelik",False),sample("çelişki","zarf"),
          sample("erteleme","zarf"),sample("erteleme","diğer ad"),sample("erteleme","iyelik",False)]
    m=measure(rows,"joint")
    check("Kayıp ve koruma",m["lost"]==m["kept"]==1)
    check("Çelişki sayımı",m["corrected"]==m["risk_match_fixed"]==1 and not m["unresolved"])
    check("Ertelemeler",m["new_right"]==m["new_wrong"]==m["still_pending"]==1)
    check("Eski seçim riski",m["prior_at_risk"]==2)
    check("Öneri toplamı",m["adverb_right"]==m["adverb_wrong"]==2 and m["proposed"]==4)
    check("Başka ad etkisi",m["other_noun_risk"]==1)
    check("Açık çelişki",effect("çelişki","zarf",False)=="çelişki sürüyor")
    check("Ertelenen",effect("erteleme","iyelik",False)=="ertelendi")
    check("Boş karşılaştırma",not measure([],"wide")["proposed"])
    return checks
