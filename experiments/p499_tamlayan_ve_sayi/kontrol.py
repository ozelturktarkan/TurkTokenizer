"""Yalnız kullanıcı koşusunda çalıştırılacak yapay örnekler."""
import json
from .bag import PL,GEN,SG3,PL3,SG2,CODES,rival,family,families,holder_plural,inspect,number
from .hazirla import require
from .izler import specifications


def tests():
    done=[]
    def check(label,ok):
        require(ok and label not in done,label)
        done.append(label)
    specs=specifications()
    def k(*tags,root="dosya",kind="NOUN",end="NOUN"):
        return json.dumps([root,kind,[[tag,"-"] for tag in tags],end])
    a=k(PL,GEN,root="okul")
    b=k(PL,SG2,root="okul")
    g=k(GEN,root="okul")
    x,y,z=k(PL,SG3),k(PL,PL3),k(PL3)
    w=k(SG3)
    acc="CASE_ACC"
    paths=[x,y,z]
    check("Üç sayı dalı",[family(v,specs)[1]for v in paths]==list(CODES))
    check("Aynı gövde",len(families(paths,specs))==1)
    check("Farklı kök",len(families([x,k(PL3,root="ev")],specs))==2)
    check("Farklı başlangıç türü",len(families([x,k(PL3,kind="PROPN")],specs))==2)
    check("Farklı son tür",len(families([x,k(PL3,end="ADJ")],specs))==2)
    check("Farklı dış hâl",len(families([x,k(PL3,acc)],specs))==2)
    check("Aynı dış hâl",len(families([k(PL,SG3,acc),k(PL3,acc)],specs))==1)
    check("Türetim ayrımı",len(families([x,k("ZERO_NOUN",PL3)],specs))==2)
    check("Sayı işaretsiz tekil iyelik",family(w,specs) is None)
    check("İkinci kişi ayrı",family(b,specs) is None)
    check("Birden çok iyelik",family(k(PL,SG3,PL3),specs) is None)
    check("Çoğul ad tekil iyelik",not holder_plural(x))
    check("İki çoğul sahip biçimi",holder_plural(y) and holder_plural(z))
    check("İkinci kişi rakibi",rival(a,b))
    check("İlgi ve iyelik yönü",not rival(b,a))
    check("Başka kök rakip sayılmaz",not rival(a,k(PL,SG2)))
    check("Eksik çoğul",not rival(g,k(SG2,root="okul")))
    check("Ekli ikinci kişi",not rival(a,k(PL,SG2,acc,root="okul")))
    check("İlgi adayı yok",inspect([[g,x]],[g],[x],specs) is None)
    check("Boş çift",inspect([],[],[],specs) is None)
    pairs=[[a,x],[a,y],[a,z],[a,w]]
    def see(ps=pairs,left=(a,),right=(x,y,z,w)):
        return inspect(ps,left,right,specs)
    base=see()
    check("Dört baş",base["modes"]["ilgi"]==[0,1,2,3])
    check("Zorlama iki baş",base["modes"]["zorla"]==[1,2])
    check("İkinci kişi yok",base["modes"]["temkinli"]==[0,1,2,3])
    check("Üçlü ve bağlantı",set(base["groups"][0]["linked"])==set(CODES))
    check("Üç ayrı dal",base["branches"]==dict(zip(CODES,[[0],[1],[2]])))
    alt=see(left=(a,b))
    check("Yalnız rakip",alt["exact"]==[b] and not alt["other"])
    check("Rakipte erteleme",alt["modes"]["temkinli"]==[])
    check("Rakipte kayıt korunur",alt["modes"]["once"]==[0,1,2,3])
    mixed=see([[g,y],[a,x]],(a,g))
    check("Aynı çifte bağlı",mixed["modes"]["ilgi"]==[1] and not mixed["modes"]["zorla"])
    check("Başka ilgi",mixed["other"]==[g] and not mixed["modes"]["temkinli"])
    check("Bağlanmayan aday",set(mixed["groups"][0]["linked"])=={"K05.1"})
    check("Kısmi aile kaydı",set(mixed["groups"][0]["available"])==set(CODES))
    check("İyeliksiz ilgi",not holder_plural(a))
    check("Belirsiz sahip",len(number(paths,paths,None,specs)["paths"])==3)
    holder=dict(keys=[g],alternative=[b])
    only=number(paths,paths,holder,specs)
    check("Koşullu tekil",only["paths"]==[x] and only["conditional"])
    check("Alternatif kaydı",only["ambiguous_owner"])
    check("Çoğul tamlayanda üçlü",len(number(paths,paths,dict(holder,keys=[a]),specs)["paths"])==3)
    check("Eksik aday",not number(paths[:2],paths,holder,specs)["complete"])
    check("Eksik üçlü",not number(paths,paths[:2],holder,specs)["paths"])
    check("Sıra bağımsızlığı",number(paths,paths[::-1],holder,specs)==only)
    check("Adaylar değişmedi",paths==[x,y,z] and pairs[0]==[a,x])
    return done
