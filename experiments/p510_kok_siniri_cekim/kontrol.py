"""Yalnız kullanıcı başlattığında çalışan yapay sınır ve kişi denetimleri."""
from experiments.p507_lik_yumusamasi.bag import catalog
from .bag import key,axes,split_trace,compare,dimensions
from .hazirla import REGISTRY,read,require
from .kisi import SECOND,THIRD,pairable,cue
from .olcum import study


def tests():
    names=[]
    def check(name,test):
        require(test and name not in names,name)
        names.append(name)
    def rejects(fn,*args):
        try:
            fn(*args)
        except (KeyError,ValueError):
            return True
        return False
    def make(root,pos,events=(),end=None):
        return key([root,pos,[[m,"-"] if isinstance(m,str) else list(m) for m in events],end or pos])
    def view(*events):
        return make("evlik","NOUN",events)
    prefix=("N_NESS_PLACE","NOUN")
    a=make("ev","NOUN",[prefix,THIRD,"CASE_LOC"])
    b=make("ev","NOUN",[prefix,SECOND,"CASE_LOC"])
    v=view(THIRD,"CASE_LOC")
    z=view(SECOND,"CASE_LOC")
    pairs=catalog(read(REGISTRY)["records"])
    p=next(q for q in pairs.values() if q["mid"]==prefix[0] and q["hard"]=="lik")
    row=dict(original=a,candidate=v,mid=prefix[0],cut="1",base="ev",suffix="liğ",word="evlik",
             rest="inde",record=p["soft_id"],partner=p["hard_id"])
    raw="evliğinde"
    def invalid(**mods):
        return rejects(split_trace,raw,dict(row,**mods),pairs)
    good=split_trace(raw,row,pairs)
    check("Fiziksel sınır",good["prefix"]==(prefix,))
    check("Tüm zincir",good["tail"]==((THIRD,"-"),("CASE_LOC","-")))
    check("Sıfır kesme",invalid(cut=0))
    check("Çekime taşma",invalid(cut=2))
    check("Çekim kaybı",invalid(cut=3))
    check("Kayıt eşi",invalid(partner="x"))
    check("Yüzey farklı",invalid(suffix="lığ"))
    check("Tür farklı",invalid(candidate=make("evlik","ADJ",[THIRD,"CASE_LOC"])))
    check("Son tür farklı",invalid(candidate=make("evlik","NOUN",[THIRD,"CASE_LOC"],"ADJ")))
    check("Kişi değişimi",invalid(candidate=z))
    check("Ara tür farklı",invalid(candidate=view((THIRD,"NOUN"),"CASE_LOC")))
    check("Hâl değişimi",invalid(candidate=view(THIRD,"CASE_ACC")))
    check("Ek sırası farklı",invalid(candidate=view("CASE_LOC",THIRD)))
    check("Aynı kökle yanlış görünüm",invalid(word="ev"))
    only={(a,v)}
    links=only|{(b,z)}
    base=compare(only,{a},a,a)
    check("Özgün yol ve seçim korunur",base["exact"] and base["kept"] and base["available"])
    check("Yalnız sınır",base["boundary_only"] and not base["additional_tail"])
    check("Yerine yazma riski",base["rewrite_risk"])
    diff=compare(links,{a,b},a,a)
    check("Kişi rakibi",diff["additional_tail"] and diff["person"] and not diff["case"])
    check("Kişi ayrımı",study(diff)=="iyelik kişisi")
    check("Yeni hedef",compare(only,{a},v,a)["split_hit"])
    check("Çekim rakibi",compare(links,{a,b},v,b)["decision"]=="çekim zinciri farklı")
    check("Sadece diğer yol",compare(only,{a,b},b,b)["indirect_risk"])
    check("Adayda olmayan seçim",rejects(compare,only,{a},v,b))
    check("Kayıtsız kaynak",rejects(compare,only,{b},b,b))
    check("Önceden bulunan görünüm",rejects(compare,only,{a,v},v,a))
    check("Birden çok kesme",rejects(compare,{(a,v),(a,z)},{a},a,a))
    check("Farklı adlar birleşmez",rejects(dimensions,[v,make("iyilik","NOUN",[THIRD,"CASE_LOC"])]))
    check("Destek yok",compare(set(),{a},a,None)["scope"]=="kanıt yok")
    check("Aynı ekler yeterli olmaz",not compare(only,{a},make("başka","NOUN",[THIRD,"CASE_LOC"]),a)["anchor"])
    check("Ortak görünüm tam eşitlik sayılmaz",compare({(a,v),(b,v)},{a,b},a,b)["shared"])
    check("İyelik ve hâl",dimensions([view("CASE_ACC"),view(THIRD)])["case"])
    check("Ek fiil",dimensions([view("COP_PRESENT","AGR_1_SING"),view("POSS_1_SING")])["other"])
    check("Sadece 2 ve 3",pairable([v,z]))
    check("Ayrı hâlde kişi karşılaştırılmaz",not pairable([v,view(SECOND,"CASE_GEN")]))
    check("Tek okuma",not pairable([v]))
    lex={"Ada'nın":[make("ada","PROPN",["CASE_GEN"])],"Ada":[make("ada","PROPN")],
         "Kaya":[make("kaya","PROPN")],"Bakanı":[make("bakan","PROPN",[THIRD])],
         "alan":[make("alan","NOUN")],"olması":[make("ol","VERB",[("VN_MA","NOUN"),THIRD],"NOUN")],
         "geldiğini":[make("gel","VERB",[("PART_DIK","NOUN"),THIRD,"CASE_ACC"],"NOUN")],
         "söyleyen":[make("söyle","VERB",[("PART_AN","ADJ")],"ADJ")]}
    def predict(words,options=(v,z)):
        return cue(words,words.index(raw),options,lex)["suggest"]
    check("Açık ikinci kişi",predict(["senin",raw])==SECOND)
    check("Açık üçüncü kişi",predict(["onun",raw])==THIRD)
    check("Çoğul kişi taşınmaz",not predict(["sizin",raw]))
    check("Kesmeli ilgi",predict(["Ada'nın",raw])==THIRD)
    check("İlgi için aday gerekir",not predict(["Kaya'nın",raw]))
    check("Özel ad dizisi",predict(["Ada","Kaya",raw])==THIRD)
    check("Unvan ve ad",predict(["Bakanı","Kaya",raw])==THIRD)
    check("Tek büyük harf yeterli değil",not predict(["Ada",raw]))
    check("Kendi belirsiz",not predict(["kendi",raw]))
    check("Senin kendi",predict(["senin","kendi",raw])==SECOND)
    check("İlgi ve aktarılan söz",predict(["kendi",raw,"geldiğini","söyleyen","Ada"])==THIRD)
    check("Noktalama sınırı",not predict(["kendi",raw,"geldiğini",",","söyleyen","Ada"]))
    check("Ad tamlaması ipucu",predict(["alan",raw,"olması"])==THIRD)
    check("Çıplak komşu yetersiz",not predict(["alan",raw]))
    check("Kişi çifti yok",not predict(["senin",raw],[v]))
    check("Cümle başı",not predict([raw]))
    return names
