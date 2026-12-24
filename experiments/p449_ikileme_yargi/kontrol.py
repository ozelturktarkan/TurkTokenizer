"""Kullanıcı koşusundaki sentetik kontroller. Panel paydalarına girmez."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require
from experiments.p448_genis_zaman_ikileme.hazirla import canon
from .bag import scan_sentence, matching, adjacent, MODES, PAIR, BOUND, SIDES


def tests():
    rules=Rules()
    passed=[]
    def check(label,condition):
        require(condition,label)
        passed.append(label)
    def key(stem,root,events,end):
        return canon([stem,root,events,end])
    def verb(stem="x",neg=False,chain=(),person="AGR_3_SING"):
        tags=list(chain)+([["POLARITY_NEG","-"]] if neg else [])+[["TAM_AOR","-"],[person,"-"]]
        return key(stem,"VERB",tags,"VERB")
    def simple(label):
        return key("x",label,[],label)
    def sentence(*pools,gap=" ",change=None):
        text=""
        units=[]
        for i,pool in enumerate(pools):
            if i:
                text+=gap if i==1 else " "
            raw="örnek"+str(i)
            units.append(dict(address=f"SYN/{i}",raw=raw,start=len(text),end=len(text)+len(raw),
                group=1,index=i,complete=True,kind="WORD",keys=sorted(pool)))
            text+=raw
        if change:
            units[1].update(change)
        return scan_sentence(rules,text,units)
    def trace(*pools):
        return sentence(*pools)[0]
    def last(*pools):
        return trace(*pools)["modes"]["joint"]
    a=verb()
    b=verb(neg=True)
    alt=verb("z")
    second=verb("z",True)
    n=simple("NOUN")
    adj=simple("ADJ")
    conj=simple("CONJ")
    pred=key("y","VERB",[["TAM_PAST","-"],["AGR_3_SING","-"]],"VERB")
    cause=[["VOICE_CAUS","VERB"]]
    passive=[["VOICE_PASS","VERB"]]
    x=verb(chain=cause)
    y=verb(neg=True,chain=cause)
    check("Aynı taban",matching([a],[b])==[[a,b]])
    check("Farklı kök",not matching([a],[second]))
    check("İki olumlu",not matching([a],[a]))
    check("Ters sıra",not matching([b],[a]))
    check("Yanlış kişi",not matching([a],[verb(neg=True,person="AGR_2_SING")]))
    check("Ad kökü",not matching([n],[b]))
    check("Sıfat-fiil",not matching([a],[key("x","VERB",[["POLARITY_NEG","-"],["PART_AOR","ADJ"]],"ADJ")]))
    check("Ettirgen zincir",matching([x],[y])==[[x,y]])
    check("Edilgen zincir",len(matching([verb(chain=passive)],[verb(neg=True,chain=passive)]))==1)
    check("Farklı çatı",not matching([x],[verb(neg=True,chain=passive)]))
    check("Zincir ve basit kök",not matching([a],[y]))
    check("İki geçerli çift",len(matching([a,alt],[b,second]))==2)
    check("Karışık havuzda çapraz çift yok",last([a,x],[b,y],[pred])["accepted"]==sorted([[a,b],[x,y]]))
    check("Temel çekim",trace([a],[b],[pred])["modes"]["base"]["witness"]["index"]==2)
    check("İki dal birlikte",last([a,n],[b],[pred])["branches"]==["K11.1","K11.2"])
    check("Tek kanıtı paylaş",last([a,alt],[b],[pred])["kept"]==[[a],[b]])
    check("Yargı yoksa ertele",last([a],[b])["role"]=="defer")
    check("İki aday korundu",last([a],[b])["kept"]==[[a],[b]])
    check("Tarz işareti",last([a,conj],[b],[pred])["role"]=="tarz")
    check("Tarzda adayların tamamı",last([a,conj],[b],[pred])["kept"]==[sorted([a,conj]),[b]])
    check("Ad önünde sıfat",last([a,adj],[b,adj],[n],[pred])["role"]=="sıfat")
    check("Niteleyiciden sonra ad",last([a,adj],[b,adj],[adj],[n],[pred])["role"]=="sıfat")
    check("Zamir ve ad rakibi",last([a,adj],[b,adj],[n,simple("PRON")],[pred])["role"]=="zaman")
    check("Çelişkide ertele",last([a,adj,conj],[b,adj],[n],[pred])["role"]=="defer")
    check("Yatay boşluk",len(sentence([a],[b],gap=" \t "))==1)
    check("Satır sonu",not sentence([a],[b],gap="\n"))
    check("Yapışık yazım",not sentence([a],[b],gap=""))
    check("Araya virgül",not sentence([a],[b],gap=", "))
    check("Farklı grup",not sentence([a],[b],change={"group":2}))
    check("Atlanan konum",not sentence([a],[b],change={"index":2}))
    check("Korunan aralık",not sentence([a],[b],change={"kind":"URL"}))
    check("Eksik arama",not sentence([a],[b],change={"complete":False}))
    check("Gelir adı kontrolü",not sentence([n,a],[pred]))
    check("Ayrı adres",rules.review(next(iter(rules.controls)),[a],[PAIR,BOUND,SIDES[0]])["status"]=="control_only")
    def noun(*tags):
        return key("x","NOUN",[[v,"-"] for v in tags],"NOUN")
    loc=noun("CASE_LOC")
    acc=noun("CASE_ACC")
    clause=key("x","VERB",[["PART_DIK","NOUN"],["POSS_3_SING","-"],["CASE_ACC","-"]],"NOUN")
    det=simple("DET")
    mood=key("x","VERB",[["TAM_IMP","-"],["AGR_2_SING","-"]],"VERB")
    part=key("x","VERB",[["PART_DIK","ADJ"]],"ADJ")
    fut=key("x","VERB",[["TAM_FUT","-"],["AGR_3_SING","-"]],"VERB")
    past=key("y","VERB",[["TAM_FUT","-"],["COP_PAST","-"],["AGR_3_SING","-"]],"VERB")
    adj_fut=key("x","VERB",[["PART_FUT","ADJ"]],"ADJ")
    def cue(*rest,mode="joint",cut=None,newline=None):
        units=[]
        text=""
        for i,z in enumerate(([a],[b],*rest)):
            if i:
                text+="\n" if i==newline else " "
            punct=isinstance(z,str)
            raw=z if punct else "öge"
            units.append(dict(raw=raw,address=f"SYN/{i}",index=i,group=int(cut is not None and i>=cut),
                     start=len(text),end=len(text)+len(raw),kind="PUNCTUATION" if punct else "WORD",
                     keys=[] if punct else sorted(z),complete=not punct))
            text+=raw
        return scan_sentence(rules,text,units)[0]["modes"][mode]["witness"]
    series=([det],[acc],";",[clause],",",[clause],[pred],".")
    check("Öbekte sıfat-fiil",cue([part,pred],[det],[n],[pred])["index"]==5)
    check("Çoğul ad",cue([adj],[noun("NUMBER_PL"),pred],[n],[pred])["index"]==5)
    check("Belirtilen ad ve emir",cue([det],[n,mood],",",[pred])["index"]==5)
    check("Gerçek emir",cue([acc],[n,mood],",",[pred])["index"]==3)
    check("Sıralı gelecek",cue([adj_fut,fut],",",[past])["alternative"]==2)
    check("Sıralı geçmiş",cue([pred],",",[pred])["index"]==2)
    check("Eski noktalı virgül",cue(*series,mode="base") is None)
    check("Açıklamalı nesne",cue(*series)["kind"]=="sıralama")
    check("Grup aşılamaz",cue(*series,cut=5) is None)
    check("Satır aşılamaz",cue(*series,newline=5) is None)
    check("Tek yan cümle",cue([det],[acc],";",[clause],[pred]) is None)
    check("Önceki nesne yok",cue([n],";",[clause],",",[clause],[pred]) is None)
    check("Arada yüklem",cue([det],[acc],";",[clause],[pred],",",[clause],[pred]) is None)
    check("İkinci sınır",cue([det],[acc],";",[clause],",",[clause],";",[pred]) is None)
    check("Ad yüklemi",cue(",",[n],[loc],".")["keys"]==[loc])
    check("Yer tamlayıcısı",cue(",",[n],[loc],[pred],".")["keys"]==[pred])
    check("Çelişen hâl",cue(",",[n],[loc,acc],".") is None)
    check("Yalnız bulunma",cue(",",[loc],".") is None)
    check("Yer ve sınır",cue(",",[n],[loc],";",[pred]) is None)
    return passed
