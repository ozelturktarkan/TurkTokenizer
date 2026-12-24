"""Yalnız kullanıcı koşusunda çalışacak tasarlanmış aday sınamaları."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from .bag import inspect_pair,describe,build_index,decide,sentence_id
from .hazirla import require


def tests():
    rules=Rules()
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def k(*tags,root="x",kind="NOUN",end=None):
        return json.dumps([root,kind,[[tag,"-"] for tag in tags],end or kind],
                          ensure_ascii=False,separators=(",",":"))
    sg,pl,num="POSS_3_SING","POSS_3_PLUR","NUMBER_PL"
    acc,gen,loc="CASE_ACC","CASE_GEN","CASE_LOC"
    bare=k(root="okul")
    adj=k(root="eski",kind="ADJ")
    owned=k(sg,acc)
    second=k("POSS_2_SING",acc)
    rival=k(acc)
    triples=[k(num,sg,acc),k(num,pl,acc),k(pl,acc)]
    outer=k(sg,"CASE_DAT",root="kapı")
    rel=k(sg,loc,"REL_KI_ADJ",end="ADJ")
    pron=k(sg,loc,"REL_KI_PRON",end="PRON")
    def sample(left=(bare,),head=(owned,),after=(),*,sid="A",text="adı",boundary=None,
               incomplete=None,shield=None,pause=None):
        units=[]
        for j,paths in enumerate((left,head,*after)):
            units.append(dict(address=next(iter(rules.controls)) if j==shield else f"{sid}/{j}",
                              raw=text if j==1 else f"s{j}",word=j!=pause,complete=j!=incomplete,
                              keys=list(paths),group=int(boundary==j)))
        return sentence_id(units),[inspect_pair(units,1,rules.controls)]
    witness=sample(head=[k(sg,loc)],sid="B",text="adında")
    def scan(*args,refs=(witness,),excluded=(),**kw):
        text,rows=sample(*args,**kw)
        return decide(rules,rows[0],text,build_index(refs,set(excluded)))
    def accepted(*args,**kw):
        return scan(*args,**kw)["modes"]["ortak"]
    normal=scan()
    check("Yalın ad ve iyelik",normal["branch"]=="K03.3" and normal["modes"]["ortak"]==[owned])
    check("Tek başına tekrar yok",not accepted(refs=[]))
    check("Aynı içerik",not accepted(refs=[sample(sid="B")]))
    check("Aynı içeriği tek say",len(scan(refs=[witness,sample(head=[k(sg,loc)],sid="C",text="adında")])["refs"])==1)
    check("Tanık olarak ayrılmış baş",not accepted(excluded=["B/1"]))
    check("Tanık olarak ayrılmış sol",not accepted(excluded=["B/0"]))
    check("Farklı baş",not accepted(refs=[sample(head=[k(sg,loc,root="y")],sid="B",text="başka")]))
    check("Farklı sol",not accepted(refs=[sample([k(root="y")],sid="B",text="başka")]))
    check("Sıfat tek başına",not accepted([adj]))
    check("Ad sıfat rakibi",not accepted([bare,adj]))
    check("Ayrı varsayım korunur",scan([bare,adj])["modes"]["tekrar"]==[owned])
    check("Aynı hâl ayrı kanıt sağlamaz",not scan([bare,adj],refs=[sample(sid="B",text="adını")])["modes"]["tekrar"])
    check("İkinci kişi rakipli tanık",not scan([bare,adj],refs=[sample(head=[k(sg,loc),k("POSS_2_SING",loc)],
                                                        sid="B",text="adında")])["modes"]["tekrar"])
    check("İlgi tamlayanı",scan([k(gen)])["scope"]=="acik_ilgi" and not accepted([k(gen)]))
    check("İlgi rakibi",not accepted([bare,k(gen)]))
    check("Çoğul ilk ad",not accepted([k(num)]))
    check("Fiil rakibi",not accepted([bare,k("TAM_EVID",kind="VERB")]))
    check("Yalın iyelik",accepted(head=[k(sg)])==[k(sg)])
    check("Belirtme tek başına",not accepted(head=[rival]))
    check("Yalın ve belirtme rekabeti",not accepted(head=[rival,k(sg)]))
    check("İkinci kişi",not accepted(head=[second]))
    check("İkinci kişi çıkar",accepted(head=[second,owned])==[owned])
    check("Çoğul rakipleri koru",accepted(head=triples)==sorted(triples))
    check("Sıralama bağımsız",accepted(head=list(reversed(triples)))==accepted(head=triples))
    check("İç türetim",not describe(k("MAKE","ZERO_NOUN",sg,acc)))
    check("Ters hâl sırası",not describe(k(acc,sg)))
    check("Çift hâl",not describe(k(sg,loc,acc)))
    check("İki ki okuması",accepted(head=[rel,pron])==sorted([rel,pron]))
    check("Ki öncesi iç baş",scan(head=[rel])["scope"]=="ki_oncesi")
    check("Bulunma olmadan ki",not describe(k(sg,"REL_KI_ADJ",end="ADJ")))
    nested=scan(head=[rival,k(sg)],after=[[outer]])
    check("Üst baş",nested["scope"]=="ust_bas" and nested["outer"]["position"]=="A/2")
    check("İçte yalın iyeliği zorlamaz",not nested["modes"]["ortak"] and nested["modes"]["bicim"]==[k(sg)])
    after=[[adj],[k(kind="DET")],[outer]]
    inner=scan(head=[k(sg,gen)],after=after)
    check("İki ara sözcük",inner["scope"]=="ic_ve_dis" and inner["gap"]==["A/2","A/3"])
    check("Dış baş ve iç baş ayrı",inner["outer"]["keys"]==[outer] and inner["modes"]["ortak"]==[k(sg,gen)])
    check("İlgi başı eksik",not accepted(head=[k(sg,gen)]))
    check("Ara fiili aşma",not accepted(head=[k(sg,gen)],after=[[k("TAM_PAST",kind="VERB")],[outer]]))
    check("Ara nesneyi aşma",not accepted(head=[k(sg,gen)],after=[[rival,adj],[outer]]))
    check("Virgülü aşma",not accepted(head=[k(sg,gen)],after=after,pause=2))
    check("Ayrı grubun başını alma",not accepted(head=[k(sg,gen)],after=after,boundary=4))
    check("Korunmuş aralıktan çıkma",not accepted(boundary=0))
    check("Sol arama eksik",not accepted(incomplete=0))
    check("Baş arama eksik",not accepted(incomplete=1))
    check("Boş baş",not accepted(head=[]))
    check("Boş sol",not accepted(left=[]))
    check("Ayrılmış birimler",len(rules.controls)==55 and not accepted(shield=0) and not accepted(shield=1))
    check("Aday kümesi",scan(head=[owned,second])["kept"]==[owned,second] and not normal["applied"])
    return passed
