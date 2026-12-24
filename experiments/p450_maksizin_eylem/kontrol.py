"""Kullanıcı koşusunda yapay tam yollarla yapısal denetimler."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p448_genis_zaman_ikileme.hazirla import canon
from .bag import scan_sentence, surface, FEATURES
from .hazirla import require


def tests():
    rules=Rules()
    passed=[]
    def check(name,ok):
        require(ok,name)
        passed.append(name)
    def key(*events,end="VERB",root="VERB",lemma="x"):
        return canon([lemma,root,[[e,"-"] for e in events],end])
    def conv(lemma,*path):
        return canon([lemma,"VERB",list(path)+[["CONV_MAKSIZIN","ADV"]],"ADV"])
    x=conv("x")
    y=conv("y",["VOICE_CAUS","VERB"])
    passive=conv("x",["VOICE_PASS","VERB"])
    other=key("CONV_MADAN",end="ADV")
    noun=key(root="NOUN",end="NOUN")
    acc=key("CASE_ACC",root="NOUN",end="NOUN")
    loc=key("CASE_LOC",root="NOUN",end="NOUN")
    finite=key("TAM_PAST","AGR_3_SING")
    imp=key("TAM_IMP","AGR_2_PLUR")
    inf=key("INF_MAK",end="NOUN")
    abl=key("INF_MAK","CASE_ABL",end="NOUN")
    part=key("PART_AN",end="ADJ")
    poss=key("PART_DIK","POSS_1_SING",end="ADJ")
    obj=key("PART_DIK","POSS_3_SING","CASE_ACC",end="NOUN")
    gen=key("VN_MA","POSS_3_SING","CASE_GEN",end="NOUN")
    adj=key(root="ADJ",end="ADJ")
    chain=key("CONV_IP",end="ADV")
    post=key(root="ADP",end="ADP")
    def make(*tail,pool=(x,noun),word="örnekmeksizin",kind="WORD",cut=None,br=None,incomplete=None):
        text=""
        seq=[]
        for k,z in enumerate((pool,*tail)):
            if k:
                text+="\n" if br==k else " "
            punct=isinstance(z,str)
            raw=z if punct else ("öge" if k else word)
            seq.append(dict(index=k,address=f"SYN/{k}",raw=raw,start=len(text),end=len(text)+len(raw),
                            group=int(cut is not None and k>=cut),complete=not punct and k!=incomplete,
                            kind="PUNCTUATION" if punct else ("WORD" if k else kind),
                            keys=[] if punct else sorted(z)))
            text+=raw
        return scan_sentence(rules,text,seq)
    def mode(*tail,m="joint",**kwargs):
        return make(*tail,**kwargs)[0]["modes"][m]
    def head(*tail,**kwargs):
        w=mode(*tail,**kwargs)["witness"]
        return w["index"] if w else None
    check("Kalın ünlü",surface("BAKMAKSIZIN"))
    check("İnce ünlü",surface("GÖZETMEKSİZİN"))
    check("Ayrı ek",not make([finite],word="bakmadan",pool=[other]))
    check("Korunmuş birim",not make([finite],kind="URL"))
    check("Yüzey tek başına yetmez",not mode([finite],pool=[noun,other])["branches"])
    check("Yalnız baş yeterli değil",not rules.review("syn",[x],["eylem_bagi"])["branches"])
    check("Yalnız biçim yeterli değil",not rules.review("syn",[x],["maksizin_bicimi"])["branches"])
    check("Ayrı kontrol",rules.review(next(iter(rules.controls)),[x],list(FEATURES))["status"]=="control_only")
    check("Hedef araması eksik",head([finite],incomplete=0) is None)
    check("Baş araması eksik",head([finite],incomplete=1) is None)
    check("Çekimli fiil",mode([finite])["branches"]==["K13.6"])
    check("Tek yol",mode([finite])["kept"]==[x])
    check("İki farklı kök",mode([finite],pool=[x,noun,y])["kept"]==sorted([x,y]))
    check("Çatı korunur",mode([finite],pool=[passive,noun])["kept"]==[passive])
    check("Baş yoksa eleme yok",mode([noun])["kept"]==sorted([x,noun]))
    check("Uyumsuz ek dizisi",head([key("TAM_PAST"),key("AGR_3_SING")]) is None)
    for stop in (".","!","?",":",";","…"):
        check("Noktalama "+stop,head(stop,[finite]) is None)
    check("Satır sonu",head([finite],br=1) is None)
    check("Grup",head([finite],cut=1) is None)
    check("Virgül",head(",",[finite])==2)
    check("İlk eylem",head([chain],[part],[adj],[finite],m="near")==1)
    check("Çekime kadar",head([chain],[part],[adj],[finite],m="finite")==4)
    check("Sıfat-fiil zinciri",head([chain],[part],[adj],[finite])==2)
    check("Niteleyici ile yer",head([part],[loc],[finite])==3)
    check("Nesne ve sıfat-fiil",head([acc],[part],[noun],[finite])==2)
    check("Yalın ad önünde",head([part],[noun],[finite])==1)
    check("Başka zarf-fiil",head([chain],[finite])==2)
    check("Sonda emir",head([acc],[imp])==2)
    check("Ara emir rakibi",head([imp,noun],[finite])==2)
    check("Mastar ve ilgeç",head([inf],[post],[finite])==1)
    check("Ayrılma hâlli mastar",head([abl],[finite])==2)
    check("İyelikli baş",head([inf],[poss],",",[finite])==2)
    check("Adlaşmış nesne",head([obj],[finite])==1)
    check("Yan cümle tamlayanı",head([gen],[noun],[finite])==1)
    check("Ayrı yollardan iyelik birleştirilmez",head([key("VN_MA","CASE_GEN",end="NOUN"),
           key("POSS_3_SING",root="NOUN",end="NOUN")],[finite])==2)
    check("Önceki çekimi aşma",head([finite],[gen])==1)
    return passed
