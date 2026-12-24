"""Yalnız kullanıcı koşusunda çalışacak yapay kişi ve koruma sınamaları."""
from experiments.p510_kok_siniri_cekim.bag import key
from .hazirla import require
from .kisi import SECOND,THIRD,paired,zone,inspect
from .olcum import status,transition,cell


def tests():
    names=[]
    def check(name,ok):
        require(ok and name not in names,name)
        names.append(name)
    def make(root,pos,*seq,end=None):
        return key([root,pos,[(m,"-") if isinstance(m,str) else m for m in seq],end or pos])
    def noun(*seq,root="genişlik",end="NOUN"):
        return make(root,"NOUN",*seq,end=end)
    a=noun(SECOND,"CASE_LOC")
    b=noun(THIRD,"CASE_LOC")
    x=noun(SECOND,"CASE_DAT")
    y=noun(THIRD,"CASE_DAT")
    rel=("REL_KI_ADJ","ADJ")
    u=noun(SECOND,"CASE_LOC",rel,end="ADJ")
    v=noun(THIRD,"CASE_LOC",rel,end="ADJ")
    loc=paired([a,b])
    other=paired([x,y])
    check("Tam kişi çifti",loc==[(a,b)])
    check("Tekrar ve sıra",paired([b,b,a])==loc)
    check("Tek kişi",not paired([a]))
    check("Eksik kişi",not paired([noun("CASE_LOC"),b]))
    check("Farklı hâl",not paired([a,y]))
    check("Farklı ad",not paired([a,noun(THIRD,"CASE_LOC",root="uzunluk")]))
    check("Değişen son tür",not paired([u,noun(THIRD,"CASE_LOC",rel)]))
    check("Değişen ara tür",not paired([u,noun(THIRD,"CASE_LOC",("REL_KI_ADJ","NOUN"),end="ADJ")]))
    check("Olay sırası",not paired([a,noun("CASE_LOC",THIRD)]))
    check("Birden çok iyelik",not paired([noun(SECOND,THIRD),noun(THIRD,THIRD)]))
    check("Çoklu çift",len(paired([a,b,x,y]))==2)
    check("Bulunma grubu",zone(loc)=="bulunma")
    check("Niteleme zinciri",zone(paired([u,v]))=="bulunma")
    check("Diğer hâl",zone(other)=="karşılaştırma")
    check("Tek yönlü bulunma",zone(paired([a,x,y]))=="karşılaştırma")
    check("Grup dışı",zone([])=="dışarıda")

    def run(left,lex=None,paths=loc,old=None):
        baseline=old or dict(cue="yeterli ipucu yok",suggest="",evidence="")
        return inspect(left+["hedef"],len(left),paths,lex or {},baseline)
    def named(*seq):
        return [make("örnek","PROPN",*seq)]
    def common(*seq):
        return [noun(*seq,root="örnek")]
    def old(cue,evidence,p=THIRD):
        return dict(cue=cue,suggest=p,evidence=evidence)
    check("Bağlam başı",not run([])["person"])
    check("Kişi çifti şart",not run(["senin"],paths=[])["person"])
    check("İkinci kişi",run(["senin"])["person"]==SECOND)
    check("Kişi ve yönelme",run(["Senin"],paths=other)["person"]==SECOND)
    check("Üçüncü kişi",run(["onun"])["person"]==THIRD)
    check("Çoğulu tekile dönüştürme",not run(["sizin"])["person"])
    check("Birinci kişi",not run(["benim"])["person"])
    check("Kendi tek başına",not run(["kendi"])["person"])
    check("Kendi ve zamir",run(["senin","kendi"],old=old("zamir ve dönüşlülük","senin kendi",SECOND))["person"]==SECOND)
    direct={"Oya'nın":named("CASE_GEN")}
    inside={"Derneği’nin":named(THIRD,"CASE_GEN")}
    check("Açık ilgi",run(["Oya'nın"],direct)["person"]==THIRD)
    check("İyelikten sonra ilgi",run(["Derneği’nin"],inside)["rule"]=="özel ad içinde iyelik ve ilgi")
    check("İç ilgi ve niteleme",run(["Derneği’nin"],inside,paired([u,v]))["person"]==THIRD)
    check("İç ilgi ve karşılaştırma",run(["Derneği’nin"],inside,other)["person"]==THIRD)
    check("Kesme tek başına",not run(["Oya'nın"])["person"])
    check("İlgi yerine ayrılma",not run(["Oya'dan"],{"Oya'dan":named("CASE_ABL")})["person"])
    check("Düzensiz iç sıra",not run(["A’nın"],{"A’nın":named("CASE_GEN",THIRD)})["person"])
    check("Ad tamlayanı",run(["evin"],{"evin":common("CASE_GEN")})["person"]==THIRD)
    check("İyelikli ad",run(["evinin"],{"evinin":common(THIRD,"CASE_GEN")})["person"]==THIRD)
    check("Tamlayan rakibi",not run(["evin"],{"evin":common("CASE_GEN")+common(SECOND)})["person"])
    check("İyelikli tamlayan rakibi",not run(["evinin"],{"evinin":common(THIRD,"CASE_GEN")+common(SECOND,"CASE_GEN")})["person"])
    title=old("özel ad dizisi","Güneş Deniz")
    amb={"Güneş":named()+common(),"Deniz":named()+common()}
    check("Başlık sınırı",not run(["Güneş","Deniz"],amb,other,title)["person"])
    check("Unvan dizisini koru",run(["Güneş","Deniz"],dict(amb,Deniz=named()),loc,title)["person"]==THIRD)
    check("Büyük harf tek başına",not run(["Güneş","Deniz"],amb)["person"])
    units={"metre":common(),"beş":[make("beş","NUM")]}
    check("Yazıyla ölçü",run(["beş","metre"],units)["strength"]=="ölçü ipucu")
    check("Rakamla ölçü",run(["12","metre"],units)["person"]==THIRD)
    check("Ölçüde bulunma şartı",not run(["12","metre"],units,other)["person"])
    check("Birim adayı gerekli",not run(["12","metre"])["person"])
    check("Bilinmeyen birim",not run(["12","başlık"],{"başlık":common()})["person"])
    check("Zamir varken zayıf ölçü",not run(["senin","beş","metre"],units)["person"])
    check("Nokta sınırı",run(["senin",".","beş","metre"],units)["person"]==THIRD)
    compound={"elma":common(),"püresi":common(THIRD)}
    check("İç tamlama",run(["elma","püresi"],compound)["strength"]=="dolaylı")
    check("Belirtme rakibi",not run(["elma","püresi"],{"elma":common(),"püresi":common(THIRD)+common("CASE_ACC")})["person"])
    check("Eksik iç tamlama",not run(["püresi"],compound)["person"])
    check("İç tamlama yalnız bulunma",not run(["elma","püresi"],compound,other)["person"])
    check("Çekimserlik",status("",[a])=="öneri yok")
    check("Dayanak yok",status(THIRD,[])=="dayanak yok")
    check("Uyum",status(SECOND,[a])=="uyum")
    check("Uyumsuzluk",status(THIRD,[a])=="incele")
    check("Yeni ipucu",transition("",THIRD)=="yeni")
    check("Kişi değişikliği",transition(SECOND,THIRD)=="kişi değişti")
    check("Geri çekme",transition(THIRD,"")=="geri çekildi")
    check("Aynı kişi",transition(SECOND,SECOND)=="sürdü")
    check("İki çekimser",transition("","")=="çekimser kaldı")
    check("Tablo metni",cell("-ki\törneği")=="'-ki örneği")
    check("Özgün iz sabit",loc==[(a,b)] and other==[(x,y)] and title["suggest"]==THIRD)
    return names
