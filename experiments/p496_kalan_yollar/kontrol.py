"""Yapay biçimler ve karşı örnekler yalnız kullanıcı koşusunda çalışır."""
import json
from .bag import views
from .hazirla import require


def tests():
    done=[]
    def check(name,test):
        require(test and name not in done,name)
        done.append(name)
    def k(root,pos,*steps,end=None):
        events=[list(a) if isinstance(a,tuple) else [a,"-"] for a in steps]
        return json.dumps([root,pos,events,end or pos],ensure_ascii=False)
    def word(raw,*keys,group=1,complete=True):
        return dict(raw=raw,group=group,word=True,complete=complete,keys=list(keys))
    def scan(keys,left=(),right=(),proof=None,twins=None,complete=True):
        seq=[*left,word("x",*keys,complete=complete),*right]
        return views(seq,len(left),keys,proof or {},twins or {})["modes"]
    def ctx(keys,*args,**kw):
        return scan(keys,*args,**kw)["context"]
    def state(pos,tag,*events,root="genç"):
        return k(root,pos,*events,(tag,"ADV"),end="ADV")
    conv,cop="CONV_KEN","COP_WHILE"
    a,b,c,d,e=[state(p,t)for p,t in (("ADJ",conv),("ADJ",cop),("NOUN",conv),("NOUN",cop),("PROPN",conv))]
    group=[a,b,c,d,e]
    proof={"genç":{"filtered":{"ADJ":["a","b"]},"expanded":{"ADJ":["b","c"]}}}
    twins={b:a,d:c}
    v=scan(group,proof=proof,twins=twins)
    check("Başlangıç",v["base"]==group)
    check("Sıfat ve eşsiz özel ad",v["context"]==[a,b,e])
    check("Son etiket ayrı",v["conv"]==[a,e])
    check("Tanık yok",ctx(group)==group)
    check("Kayıt doğrulanmamış",scan(group,proof=proof)["conv"]==[a,b,e])
    check("Kısmi etiket",ctx([a,c,d],proof=proof)==[a,c,d])
    check("Sıra",ctx([d,c,b,a],proof=proof)==[b,a])
    check("Eksik arama",ctx(group,proof=proof,complete=False)==group)
    def no_choice(q):
        return ctx(group,proof={"genç":dict(proof["genç"],expanded=q)})==group
    check("Tek belge",no_choice({"ADJ":["a"]}))
    check("Tekrarlı belge",no_choice({"ADJ":["a","a"]}))
    check("Farklı tür",no_choice({"NOUN":["c","d"]}))
    check("Çatışan tanık",no_choice({"ADJ":["a","b"],"NOUN":["c"]}))
    person=[state("NOUN",t,p,"CASE_LOC",root="yaş") for p in ("POSS_2_SING","POSS_3_SING") for t in (conv,cop)]
    prop=word("Ece",k("ece","PROPN"))
    num=word("dört",k("dört","NUM"))
    child=word("abisi",k("abi","NOUN","POSS_3_SING"))
    check("Üçüncü kişi",ctx(person,[prop,num],[child])==person[2:])
    check("Yalnız sayı",ctx(person,[num],[child])==person)
    check("Sağ iyelik yok",ctx(person,[prop,num])==person)
    check("Öbek sınırı",ctx(person,[prop,dict(num,group=2)],[child])==person)
    check("İyelikte rakip",ctx(person,[prop,num],[word("x",*child["keys"],k("x","NOUN"))])==person)
    check("Kişi eşsiz",ctx(person[:2],[prop,num],[child])==person[:2])
    end=["POLARITY_NEG","TAM_OPT","AGR_1_SING"]
    pair=[k("i","VERB",("VOICE_PASS","VERB"),*end),k("in","VERB",*end)]
    direction=word("aşağı",k("aşağı","ADV"))
    check("Hareket ve yön",ctx(pair,[direction])==pair[1:])
    check("Yön eksik",ctx(pair)==pair)
    check("Doğru tek başına",ctx(pair,[word("doğru",k("doğru","ADP"))])==pair)
    check("Sınır aşılamaz",ctx(pair,[dict(direction,group=0)])==pair)
    check("İkinci kişi",len(ctx([x.replace("AGR_1_SING","AGR_2_SING")for x in pair],[direction]))==2)
    short=k("kapa","VERB",("VOICE_CAUS","VERB"),"TAM_AOR",(conv,"ADV"),end="ADV")
    long=k("kapat","VERB","TAM_AOR",(conv,"ADV"),end="ADV")
    test=scan([short,long])
    check("Ettirgen iki seçenek",test["context"]==[short,long])
    check("Gövde tercihi",test["lexical"]==[long])
    check("Çatı tercihi",test["derived"]==[short])
    check("Tek aday",all(v==[long] for v in scan([long]).values()))
    check("Boş öneri",all(not v for v in scan([]).values()))
    n=k("iyi","NOUN","NUMBER_PL")
    z=k("iyi","ADJ",("ZERO_NOUN","NOUN"),"NUMBER_PL",end="NOUN")
    v=scan([z,n])
    check("İki ad yolu",v["context"]==[z,n])
    check("Doğrudan ad",v["lexical"]==[n])
    check("Adlaşmış sıfat",v["derived"]==[z])
    check("Farklı ad",len(scan([z,k("ev","NOUN","NUMBER_PL")])["lexical"])==2)
    gen=word("onun",k("iş","NOUN","CASE_GEN"))
    conj=word("ve",k("ve","CONJ"))
    head=word("işler",k("iş","NOUN","NUMBER_PL"))
    pas=("VOICE_PASS","VERB")
    tail=[("PART_DIK","ADJ"),"POSS_3_SING"]
    direct=k("bağla","VERB",pas,*tail,end="ADJ")
    forms=[k("bağ","NOUN",("ACQUIRE","VERB"),*tail,end="ADJ"),direct,
           k("bağ","NOUN",("MAKE","VERB"),pas,*tail,end="ADJ")]
    right=word("bağlanacağı",k("bağla","VERB",pas,("PART_FUT","ADJ"),"POSS_3_SING",end="ADJ"))
    check("Ortak çoğul baş",ctx(forms,[gen],[conj,right,head])==[direct])
    check("Tamlayan yok",ctx(forms,[],[conj,right,head])==forms)
    check("Baş yok",ctx(forms,[gen],[conj,right])==forms)
    check("İkinci fiilimsi eksik",ctx(forms,[gen],[conj,dict(right,complete=False),head])==forms)
    check("Bağlaç yok",ctx(forms,[gen],[head,right,head])==forms)
    check("Ek kök",len(ctx(forms+[k("oku","VERB",pas,*tail,end="ADJ")],[gen],[conj,right,head]))==4)
    return done
