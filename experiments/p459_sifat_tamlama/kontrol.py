"""Kullanıcı koşusunda yapay çiftler. P458 doğal koşusu tekrarlanmaz."""
import json
from experiments.p416_ortak_morfolojik_kurallar_archive.ortak import Rules
from experiments.p458_belirtisiz_tamlama.bag import inspect_pair,VALID
from .hazirla import require
from .bag import ADJ,NOUN,context,decide,select


def tests():
    rules=Rules()
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,kind,*tags,end=None):
        return json.dumps([root,kind,[[v,"-"] for v in tags],end or kind],ensure_ascii=False,separators=(",",":"))
    def head(root="y",case="CASE_ACC"):
        return key(root,"NOUN","POSS_3_SING",case)
    noun=key("x","NOUN")
    adj=key("x","ADJ")
    derived=key("z","NOUN","FOR",end="ADJ")
    imperative=key("x","VERB","TAM_IMP","AGR_2_SING")
    adv=key("x","ADV")
    participle=key("v","VERB","PART_MIS",end="ADJ")
    normal=("x",[noun,adj])
    nominal=("x",[noun,derived])
    obj=("y",[head()])
    degree=("daha",[key("daha","ADV")])
    count=("bir",[key("bir","NUM")])
    conj=("veya",[key("veya","CONJ")])
    conv=("olarak",[key("ol","VERB","CONV_ARAK",end="ADV")])
    def record(sid,row):
        return dict(sid=sid,units=[dict(address=f"{sid}/{j}",group=0,complete=True,raw=w,word=bool(ks),keys=ks)
                for j,(w,ks) in enumerate(row)])
    manner=record("B",[normal,conv])
    other=record("C",[normal,("z",[head("z")])])
    graded=record("D",[degree,("w",[key("w","ADJ"),key("w","NOUN")]),obj])
    anchor=record("E",[nominal,("yde",[head(case="CASE_LOC")])])
    def scan(row=(normal,obj),i=None,refs=(),blocked=(),boundary=None,missing=None):
        item=record("A",row)
        group=item["units"]
        if i is None:
            i=len(group)-1
        if boundary is not None:
            group[boundary]["group"]=1
        if missing is not None:
            group[missing]["complete"]=False
        records=[item,*refs]
        frozen={}
        for r in records:
            for j,u in enumerate(r["units"]):
                t=inspect_pair(r["units"],j,rules.controls)
                if t["scope"] in VALID:
                    t["modes"]["sinir"]=t["head"]
                frozen[u["address"]]=t
        exclude=set(blocked)|set(rules.controls)
        if anchor in refs:
            frozen[group[i]["address"]]["refs"]=[dict(position="E/1",case="CASE_LOC")]
        index=context(records,frozen,exclude)
        return decide(rules,group,i,frozen,index,exclude)
    def chosen(*args,mode="ortak",**kwargs):
        return scan(*args,**kwargs)["modes"][mode]["branch"]
    basic=scan()
    check("İki dal ayrı konumlarda",basic["active"] and basic["branches"][ADJ]["left"]==[adj]
          and basic["branches"][NOUN]["left"]==[noun])
    check("Sıfat ve baş",basic["branches"][ADJ]["head"]==[head()])
    check("İyelikli baş tek başına yetmez",not basic["common"])
    check("Sıfat denemesi",chosen(mode="sifat")==ADJ)
    check("Ad denemesi",chosen(mode="ad")==NOUN)
    check("Derece",chosen([degree,normal,obj])==ADJ)
    check("Sadece yazım yetersiz",chosen([("daha",[noun]),normal,obj]) is None)
    check("Türemiş sıfat ile derece",not chosen([degree,nominal,obj],refs=[anchor]))
    check("Ad ve farklı hâl",chosen([nominal,obj],refs=[anchor])==NOUN)
    check("Ayrı hâl tanığı dışarıda",not chosen([nominal,obj],refs=[anchor],blocked=["E/1"]))
    e=scan([nominal,obj])["evidence"]
    repeated=dict(e,cases=["E/1"])
    check("Başka hâlle ad dalı",select(repeated,"ortak")[0]==NOUN)
    check("Yerel aşamaya sızma",not select(repeated,"yerel")[0])
    check("Sıfat varken yalın ad dayatılamaz",not select(dict(basic["evidence"],cases=["E/1"]),"ortak")[0])
    check("Eylem rakibi",not chosen([("x",[noun,participle,imperative]),obj]))
    check("Yalnız sıfat",not scan([("x",[adj]),obj])["active"])
    check("Yalnız ad",not scan([("x",[noun]),obj])["active"])
    check("İlgi tamlayanı",not scan([("x",[noun,adj,key("x","NOUN","CASE_GEN")]),obj])["active"])
    check("İkinci kişi başı",not scan([normal,("y",[key("y","NOUN","POSS_2_SING","CASE_ACC")])])["active"])
    check("İyeliksiz baş",not scan([normal,("y",[key("y","NOUN","CASE_ACC")])])["active"])
    check("Ölçü öbeği",scan([count,("x",[noun,adj,derived]),obj])["modes"]["ortak"]["reason"]=="olcu_rakibi")
    check("Kalıp ihtimali",scan([("x",[noun,adj,adv]),("y",[head(case="CASE_DAT")])])["evidence"]["idiom"])
    check("Tek bir zarf tanığı yetmez",not chosen(refs=[manner],mode="genis"))
    check("Çeşitli başlar yetmez",not chosen(refs=[other],mode="genis"))
    check("Geniş karşılaştırma",chosen(refs=[manner,other],mode="genis")==ADJ)
    check("İkinci aşamayı ana sayma",not chosen(refs=[manner,other]))
    check("Aynı baş ve derece",chosen(refs=[graded],mode="genis")==ADJ)
    repeated_text=[normal,conv,normal,obj]
    duplicate=scan(repeated_text,refs=[record("F",repeated_text),other])
    check("Aynı içerik dışarıda",not duplicate["evidence"]["manner"] and
          duplicate["evidence"]["varied"]==["C/1"] and not duplicate["modes"]["genis"]["branch"])
    check("Kontrol tanığı kapalı",not chosen(refs=[manner,other],blocked=["B/0"],mode="genis"))
    check("Zarf fiili engelle",not chosen(refs=[manner,other],blocked=["B/1"],mode="genis"))
    check("Yanlış olarak adayı",not chosen(refs=[record("F",[normal,("olarak",[noun])]),other],mode="genis"))
    pair=[normal,obj,conj,normal,("z",[head("z")])]
    aligned=scan(pair,refs=[manner])
    check("Eşgüdüm",aligned["evidence"]["parallel"]=="A/1")
    check("İki ayrı dayanak",aligned["modes"]["ortak"]["branch"]==ADJ)
    check("Diğer eş",chosen(pair,i=1,refs=[manner])==ADJ)
    check("Tanık duyarlılığı",aligned["sensitivity"]["ortak"]==["B/0"])
    check("Bağlaç tek başına yetmez",not chosen(pair))
    check("Grup sınırı",not chosen(pair,boundary=2,refs=[manner]))
    check("Noktalama",not chosen([normal,obj,(",",[]),normal,pair[-1]],refs=[manner]))
    check("Dış hâl uyumsuz",not chosen(pair[:-1]+[("z",[head("z","CASE_LOC")])],refs=[manner]))
    check("Aynı ad tekrarı",not chosen(pair[:-1]+[obj],refs=[manner]))
    check("Engelli baş",not scan(blocked=["A/1"])["active"])
    check("Engelli sol",not scan(blocked=["A/0"])["active"])
    check("Eksik aday",not scan(missing=1)["active"])
    check("Farklı grup",not scan(boundary=1)["active"])
    check("Aday sırası",scan([("x",[adj,noun]),obj])["branches"]==basic["branches"])
    check("Fiziksel küme",not basic["applied"] and basic["kept"]==[head()])
    return passed
