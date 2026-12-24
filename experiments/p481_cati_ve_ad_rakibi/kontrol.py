"""Yalnız kullanıcı koşusunda çalışır."""
import json
from .hazirla import require
from .bag import evaluate


def tests():
    passed = []
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,*tags,end=None):
        return json.dumps([root,pos,[[t,"-"] for t in tags],end or pos],ensure_ascii=False)
    def word(raw,*keys,group=0,complete=True):
        return dict(raw=raw,keys=list(keys),word=bool(keys),group=group,complete=complete)
    def run(words,i,old,branch="K16.4",links=None):
        seq = [dict(v,address=str(n)) for n,v in enumerate(words)]
        return evaluate(seq,i,branch,old,links or {})
    def flag(*args,**kwargs):
        return run(*args,**kwargs)["review"]
    plural = key("kitap","NOUN","NUMBER_PL")
    part = key("kitapla","VERB","PART_AOR",end="ADJ")
    books = word("kitaplar",plural,part)
    future = word("gelecek",key("gel","VERB","TAM_FUT","AGR_3_SING"))
    gen = word("işin",key("iş","NOUN","CASE_GEN"))
    det = word("bu",key("bu","DET"))
    noun = word("ev",key("ev","NOUN"))
    reciprocal = {0:("K16.4","1"),1:("K16.1","0")}
    f = run([books,future],0,[part],links=reciprocal)
    check("Ters yüklem bağı",f["review"]["alternatives"]==[plural])
    check("Eski yol korunur",f["old"]==f["full"]==[part] and not f["applied"])
    check("Karşılıklı bağ yok",flag([books,future],0,[part]) is None)
    check("Yüklem değil",flag([books,noun],0,[part],links=reciprocal) is None)
    check("Çoğul aday yok",flag([word("kitaplar",part),future],0,[part],links=reciprocal) is None)
    check("Belirleyici ve tamlayan",bool(flag([det,books,gen],1,[part])))
    check("Belirleyici yok",flag([noun,books,gen],1,[part]) is None)
    check("Tamlayan yok",flag([det,books,noun],1,[part]) is None)
    check("Grup sınırı",flag([det,books,dict(gen,group=1)],1,[part]) is None)
    check("Başka dal",flag([det,books,gen],1,[part],"K16.2") is None)
    check("Arama eksik",flag([det,dict(books,complete=False),gen],1,[part]) is None)
    unit = key("kilo","NOUN","FOR",end="ADJ")
    p = key("dol","VERB","PART_AOR","FOR",end="ADJ")
    scale = word("kiloluk",unit,p)
    num = word("beş",key("beş","NUM"))
    check("Sayı ve ölçü",flag([num,scale,noun],1,[p])["alternatives"]==[unit])
    check("Rakam ve ölçü",bool(flag([word("5"),scale,noun],1,[p])))
    check("Ölçü öncesi sayı yok",flag([noun,scale,noun],1,[p]) is None)
    check("Ad yolu yok",flag([num,word("kiloluk",p),noun],1,[p]) is None)
    check("Sonda ölçü",flag([num,scale],1,[p]) is None)
    conj = word("eğer",key("eğer","CONJ"),part)
    cond = word("gelirse",key("gel","VERB","TAM_AOR","COP_COND","AGR_3_SING"))
    check("Koşul başında bağlaç",bool(flag([conj,noun,cond],0,[part])))
    check("Koşul yok",flag([conj,noun,future],0,[part]) is None)
    check("Virgül engeli",flag([conj,noun,word(","),cond],0,[part]) is None)
    def owned(root,pos,*prefix):
        return key(root,pos,*prefix,"PART_FUT","POSS_3_SING",end="NOUN")
    via = owned("tamam","ADJ","A_ACQUIRE")
    direct = owned("tamamla","VERB","VOICE_PASS")
    paths = [via,direct]
    head = word("tamamlanacağı",*paths)
    x = run([gen,head,noun],1,paths,"K16.3")
    check("Tamlayan ve edilgen",x["shape"]==x["full"]==[direct])
    check("Tamlayan gerekli",run([noun,head,noun],1,paths,"K16.3")["full"]==paths)
    check("Tek destek",run([gen,head,noun],1,[via],"K16.3")["full"]==[via])
    check("İçerik başı yok",run([gen,head],1,paths,"K16.3")["full"]==paths)
    def derived(root,pos,first,indirect=False):
        path = [[first,"VERB"],["PART_FUT","ADJ" if indirect else "NOUN"]]
        if indirect:
            path.append(["ZERO_NOUN","NOUN"])
        return json.dumps([root,pos,path+[["POSS_3_SING","-"]],"NOUN"],ensure_ascii=False)
    a = derived("tamam","ADJ","A_ACQUIRE",True)
    b = derived("tamam","ADJ","A_ACQUIRE")
    d = derived("tamamla","VERB","VOICE_PASS")
    def support(options):
        return run([gen,word("tamamlanacağı",*options),noun],1,options,"K16.3")
    z = support([a,b,d])
    check("Dolaylı adlaşmanın eş yolu",z["shape"]==[d] and len(z["reasons"])==2)
    check("Doğrudan yol eksik",support([a,d])["full"]==[a,d])
    and_word = word("ve",key("ve","CONJ"))
    group = [gen,head,and_word,head,noun]
    links = {1:("K16.4","4"),3:("K16.2","4")}
    check("Ortak baş sol",run(group,1,paths,links=links)["full"]==[direct])
    check("Ortak baş sağ",run(group,3,paths,"K16.2",links)["full"]==[direct])
    check("Başlar farklı",run(group,1,paths,links={1:("K16.4","4"),3:("K16.2","5")})["full"]==paths)
    check("Bağlaç yok",run([gen,head,noun,head,noun],1,paths,links=links)["full"]==paths)
    chain = owned("art","VERB","VOICE_CAUS","VOICE_PASS")
    lexical = owned("artır","VERB","VOICE_PASS")
    c = [chain,lexical]
    clause = [gen,word("artırılacağı",*c),noun]
    y = run(clause,1,c,"K16.3")
    check("Ettirgen ve edilgen",y["shape"]==c and y["full"]==[chain])
    check("İkinci görev aynı",run(clause,1,c,"K17.2")["full"]==y["full"])
    check("İlgi sınır dışı",run([dict(gen,group=1)]+clause[1:],1,c,"K16.3")["full"]==c)
    other = owned("ara","VERB","VOICE_PASS")
    check("Ayrı gövde",run([gen,word("x",chain,other),noun],1,[chain,other],"K16.3")["full"]==[chain,other])
    left = key("çık","VERB","VOICE_CAUS","VOICE_PASS","ABILITY","PART_AOR",end="ADJ")
    right = key("çıkar","VERB","VOICE_PASS","ABILITY","PART_AOR",end="ADJ")
    attr = word("çıkarılabilir",left,right)
    check("Yeterlik ve ad",run([attr,noun],0,[left,right])["full"]==[left])
    check("Yalın sıfat",run([attr],0,[left,right])["full"]==[left,right])
    move = key("in","VERB","TAM_OPT","AGR_1_SING")
    passive = key("i","VERB","VOICE_PASS","TAM_OPT","AGR_1_SING")
    m = word("ineyim",move,passive)
    direction = word("aşağı",key("aşağı","ADV"))
    check("Yön ve istek",run([direction,m],1,[move,passive],"K09.1")["full"]==[move])
    check("Yön eksik",run([noun,m],1,[move,passive],"K09.1")["full"]==[move,passive])
    check("Yön sınır dışı",run([direction,word(","),m],2,[move,passive],"K09.1")["full"]==[move,passive])
    check("Destek yok",run([m],0,[],"K09.1")["full"]==[])
    try:
        run([m],0,[chain])
    except ValueError:
        protected = True
    else:
        protected = False
    check("Yabancı yol",protected)
    return passed
