"""Koşunun iç denetimleri. Hazırlık bunları çalıştırmaz."""
from experiments.p510_kok_siniri_cekim.bag import key
from .bag import (SECOND,THIRD,GEN,WINDOW,marks,plain,last_case,nonfinite,
                  unit,predicate,nominal_predicate,left_side,examine)
from .olcum import classify,measure
from .hazirla import require


def tests():
    checks=[]
    def check(name,ok):
        require(ok and name not in checks,name)
        checks.append(name)
    def form(root,*seq,start="NOUN",end="NOUN"):
        return key([root,start,[[m,"-"] for m in seq],end])
    def base(pos):
        return form("b",start=pos,end=pos)
    def pair(case,start="NOUN"):
        prefix=() if start=="NOUN" else ("ZERO_NOUN",)
        return [form("ev",*prefix,p,case,start=start) for p in (SECOND,THIRD)]
    def verb(*seq):
        return form("bak",*seq,start="VERB",end="VERB")
    def fails(fn):
        try:
            fn()
        except ValueError:
            return True
        return False
    loc=pair("CASE_LOC")
    abl=pair("CASE_ABL")
    equ=pair("CASE_EQU")
    dat=pair("CASE_DAT")
    adv=base("ADV")
    n=base("NOUN")
    adj=base("ADJ")
    gen=form("ev",GEN)
    inner=form("ev",THIRD,GEN)
    pron=form("kişi",GEN,start="PRON",end="PRON")
    acc=form("ev","CASE_ACC")
    to=form("ev","CASE_DAT")
    owned=form("oda",THIRD)
    v=verb("TAM_PAST","AGR_3_SING")
    v1=verb("TAM_PAST","AGR_1_SING")
    part=form("oku","PART_MIS",start="VERB",end="ADJ")
    act=form("oku","VN_MA","CASE_DAT",start="VERB")
    conv=form("oku","CONV_IP",start="VERB",end="ADV")
    lex={"x":loc+[adv],"y":abl+[adv],"e":equ+[adv],"d":dat+[adv],
         "özne":[n,base("PROPN")],"n":[n],"ad":[n],"sıfat":[adj],"z":[adv],
         "g":[gen],"p":[pron],"i":[inner],"r":[inner,gen],"s":[inner,pron],
         "A":[base("PROPN")],"B":[base("PROPN")],"b":[base("PROPN")],
         "k":[base("NUM")],"t":[base("DET")],"nesne":[acc],"yön":[to],"baş":[owned],
         "v":[v],"birinci":[v1],"emir":[verb("TAM_IMP","AGR_2_SING")],
         "h":[v,part],"çift":[v,n],"orta":[part],"isim":[act],"ulaç":[conv]}
    def view(*tail):
        return unit(["x",*tail],0,lex)
    def head(*tail):
        sites,_,_,_,closed=view(*tail)
        return predicate(sites,closed)
    def probe(left,word,tail,ps=None,previous="",local=False,source=None):
        pairs=ps or [{"x":loc,"y":abl,"d":dat,"e":equ}[word]]
        return examine(left+[word]+tail,len(left),source or lex,pairs,previous,local)
    check("İlgi",last_case(inner,GEN))
    check("Ad sonu",not last_case(n,GEN))
    check("Özgün sıra",marks(inner)==(THIRD,GEN))
    check("Yalın tür",plain([n,adj],"ADJ"))
    check("Çekimli tür yalın sayılmaz",not plain([gen],"NOUN"))
    check("Ortaç",nonfinite(part))
    check("Eylem adı",nonfinite(act))
    check("Ulaç",nonfinite(conv))
    check("Çekimli yüklem",not nonfinite(v))
    check("Boş bağlam",head()==(-1,"açık",[],[]))
    check("Yalnız emir",head("emir")[0]==-1)
    check("Nokta geçilmez",not view(".","v")[0])
    check("Tırnak sınırı",head("n",'"',"v")[0]==-1)
    check("Noktalı virgül",head("n",";","v")[0]==-1)
    check("Giriş virgülü",view(",","n","v")[1])
    check("Ara virgül",view(",", "n",",","v")[2]==1)
    check("Dizi kesilir",head("n",",","n",",","v")[0]==-1)
    check("Kesin çekimden sonra virgül",len(view("v",",","n")[0])==1)
    check("Parantez yüklemi",head("(","v",")","birinci")[2]==[v1])
    check("İç içe parantez",head("(","[","v","]",")","birinci")[2]==[v1])
    check("Açık parantez",not view("(","v")[4] and head("(","v")[0]==-1)
    check("Pencere sonu",head(*(["n"]*(WINDOW-1)+["v"]))[0]==WINDOW-1)
    check("Pencere dışı",head(*(["n"]*WINDOW+["v"]))[0]==-1)
    check("Pencere sonu yüklem sanılmaz",head(*(["n"]*(WINDOW-1)+["h","n"]))[0]==-1)
    check("Erken fiilimsi",head("h","n","v")[0]==2)
    check("Fiilimsi rakibi kaydı",head("h","v")[3]==[[1,"h","fiilimsi rakibi"]])
    check("Ad rakibi kaydı",head("çift","v")[3]==[[1,"çift","başka tür"]])
    check("Sonda çift okuma",head("h",".")[1]=="sonda çekim")
    check("Kesin çekim önce",head("v","birinci")[2]==[v])
    check("Yalnız ad yetmez",not nominal_predicate(view("n")[0]))
    check("Belirleyici ve ad",head("t","n",".")[1]=="ad yüklemi")
    check("Tamlayan ve tamlanan",head("g","sıfat","baş")[2]==[owned])
    check("Yalın ad yetersiz",head("g","n")[0]==-1)
    check("İyelik tek başına yetmez",head("sıfat","baş")[0]==-1)
    check("Sol sınır",not left_side(["x","özne"],0,lex)["subject"])
    check("Özne adayı",left_side(["özne","z","x"],2,lex)["subject"]=="özne")
    check("İki ara sözcük",not left_side(["özne","z","z","x"],3,lex)["subject"])
    check("İç iyelik ve ilgi",left_side(["i","x"],1,lex)["inner"])
    check("Her yolda iç iyelik gerekir",not left_side(["r","x"],1,lex)["inner"])
    check("Zamir rakibi",not left_side(["s","x"],1,lex)["inner"])
    check("Rakam ve ad",left_side(["4","n","x"],2,lex)["quantity"])
    check("Sayı adayı",left_side(["k","n","x"],2,lex)["quantity"])
    check("Özel ad dizisi",left_side(["A","B","x"],2,lex)["names"])
    check("Büyük harf tek başına yetmez",not left_side(["A","X","x"],2,lex)["names"])
    check("Küçük harf",not left_side(["A","b","x"],2,lex)["names"])
    a=probe(["i"],"x",[",","n","v"])
    check("Öbek ve çekim",a["joint"]==adv and a["link"])
    check("Önceki kişi çekilir",not probe(["i"],"x",[",","n","v"],previous=THIRD)["person"])
    check("İkinci kişi korunur",probe(["i"],"x",[",","n","v"],previous=SECOND)["person"]==SECOND)
    check("Yüklemsiz sınır",probe(["i"],"x",[",","n"])["edge"]==adv and not probe(["i"],"x",[",","n"])["joint"])
    check("Fiil tek başına yetmez",not probe(["n"],"x",["v"])["joint"])
    check("Sayı ve nesne",probe(["k","n"],"x",["nesne","v"])["joint"]==adv)
    check("Nesnesiz sayı",not probe(["k","n"],"x",["n","v"])["joint"])
    check("Özel ad ve ad yüklemi",probe(["A","B"],"x",["g","baş"])["joint"]==adv)
    check("Özel ad ve eylem adı",probe(["A","B"],"x",["yön","isim","v"])["joint"]==adv)
    check("Öbek ve ulaç",probe(["i"],"y",["nesne","ulaç","v"])["joint"]==adv)
    check("İç iyelik tek başına yetmez",not probe(["i"],"y",["n","v"])["joint"])
    check("Ad yüklemi ve virgül",probe(["i"],"d",[",","t","n"])["joint"]==adv)
    check("Kişili zamir",not probe(["p"],"x",[",","n","v"])["joint"])
    check("Başka iyeliksiz ad",not probe(["i"],"x",[",","n","v"],source={**lex,"x":lex["x"]+[n]})["joint"])
    check("Önceki yerel işaret",probe([],"y",["n"],local=True)["joint"]==adv)
    eq=probe(["özne","z"],"e",["v","."],local=True)
    check("Tam ad anahtarı",eq["joint"]==equ[1] and eq["person"]==THIRD)
    check("Ad yolu yerel karşılaştırmadan ayrı",eq["local"]==eq["edge"]==adv)
    check("Özne olmadan kişi atanmaz",not probe([],"e",["v"],local=True)["person"])
    check("Kişi uyuşmazlığı ertelenir",not probe(["özne"],"e",["birinci"],local=True)["joint"])
    check("Bitişik olmayan fiil",not probe(["özne"],"e",["n","v"],local=True)["joint"])
    check("Belirsiz fiil",not probe(["özne"],"e",["h"],local=True)["joint"])
    check("Türetme ayrı",probe(["özne"],"e",["v"],ps=[equ,pair("CASE_EQU","ADJ")],
          source={**lex,"e":lex["e"]+pair("CASE_EQU","ADJ")},local=True)["joint"]==adv)
    check("Başka kişi kodu",fails(lambda:probe([],"e",["v"],previous="POSS_1_SING")))
    check("Zarf eksik",fails(lambda:probe([],"x",[],source={**lex,"x":loc})))
    check("Çift eksik",fails(lambda:probe([],"x",[],source={**lex,"x":[adv,loc[1]]})))
    def sample(group,gold,answer):
        return dict(group=group,adv=adv,gold=gold,joint=answer,local=adv,reference=THIRD,selector="match")
    rows=[sample("çelişki",adv,adv),sample("eşitlik",equ[1],equ[1]),sample("kişi",loc[1],adv),
          sample("zarf",adv,adv),sample("kalan",loc[1],""),sample("kalan",loc[1],adv)]
    m=measure(rows,"joint")
    check("Tam yol toplamı",m["proposed"]==5 and m["right"]==3 and m["wrong"]==2)
    check("Kayıp ve risk",m["wins_lost"]==1 and m["prior_risk"]==2)
    check("Eşitlik tam eşleşmesi",m["exception_exact"]==1 and not m["exception_held"])
    check("Zarf koruması",m["adverbs_kept"]==1 and not m["adverbs_lost"])
    check("Çözülen çelişki",m["fixed"]==1)
    check("Kalan risk",m["new_wrong"]==m["silent"]==1)
    check("Ad çözümü",classify(rows[1])=="tam ad yolu")
    check("Ertelenen çözüm sayılmaz",classify(dict(rows[1],joint=""))=="öneri geri çekildi")
    check("Boş ölçüm",not measure([],"joint")["right"])
    return checks
