"""Kullanıcı koşusundaki sentetik kontroller. Panel paydalarına girmez."""
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .hazirla import require,canon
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
    check("Tek aday koşulu",trace([a],[b],[pred])["common"])
    check("Ad rakibi",not trace([n,a],[b],[pred])["common"])
    check("İki dal birlikte",last([a,n],[b],[pred])["branches"]==["K11.1","K11.2"])
    check("Tek kanıtı paylaş",last([a,alt],[b],[pred])["kept"]==[[a],[b]])
    check("Yargı yoksa ertele",last([a],[b])["role"]=="defer")
    check("Yalnız biçim varsayımı",trace([a],[b])["modes"]["pair"]["accepted"]==[[a,b]])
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
    return passed
