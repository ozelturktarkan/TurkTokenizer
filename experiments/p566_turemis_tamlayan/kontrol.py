"""Yalnız yapay birimlerle sınır, çözümleme, sıklık ve sayım denetimleri."""
from dataclasses import replace
from types import SimpleNamespace
from .hazirla import pack,require
from .kural import Unit,inspect_unit,derived_modifier
from .izler import adjacent
from .olcum import family,counts

def tests(cfg):
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def key(root,pos,tags,end="NOUN"):
        return pack([root,pos,[[t,kind] for t,kind in tags],end])
    def noun(raw,analysis):
        return Unit(raw,analysis,(analysis,),True,"MORPH","MORPH")
    def source(raw,root,tags):
        return replace(noun(raw,key(root,"VERB",tags)),original="BPE")
    vn=("VN_MA","NOUN")
    p3=("POSS_3_SING","-")
    dat=("CASE_DAT","-")
    acc=("CASE_ACC","-")
    gen=("CASE_GEN","-")
    ness=("A_NESS","NOUN")
    left=noun("incelik",key("ince","ADJ",[ness]))
    base=source("çalışmasına","çalış",[vn,p3,dat])
    alt=key("çalışma","NOUN",[p3,dat])
    bare=key("çalışma","NOUN",[])
    words={"çalışma":{bare:2}}
    owner=noun("ustanın",key("usta","NOUN",[gen]))
    def route(w=base,l=left,o=None,counts_by_form=words):
        return inspect_unit(w,l,o,counts_by_form)["route"]
    check("Kapsam",sum(cfg["groups"].values())==752 and cfg["controls"]==720)
    check("Sabit korumalar",(cfg["protected"],cfg["blocked"],cfg["historical"])==(22021,17,489))
    check("Sıfattan türemiş ad",derived_modifier(left))
    check("İki kanıtla geri dönüş",route()=="BPE")
    check("Aynı kökün doğrudan ad okuması",route(l=noun("incelik",key("incelik","NOUN",[])))=="MORPH")
    check("Çekimli tamlayan",route(l=noun("inceliği",key("ince","ADJ",[ness,acc])))=="MORPH")
    check("Başka adaydan tür alınmaz",route(l=replace(left,key=bare,keys=(bare,left.key)))=="MORPH")
    check("Kayıtsız sol seçim",route(l=replace(left,keys=()))=="MORPH")
    check("Solda arama eksik",route(l=replace(left,ready=False))=="MORPH")
    check("Sol seçim BPE",route(l=replace(left,current="BPE"))=="MORPH")
    check("Solda eksik bağlam",route(l=None)=="MORPH")
    check("Açık ilgi eki",route(o=owner)=="MORPH")
    check("Eski kabul saklı",route(replace(base,original="MORPH"))=="MORPH")
    check("Eski ret saklı",route(replace(base,current="BPE"))=="BPE")
    check("Tamamlanmayan arama",route(replace(base,ready=False))=="MORPH")
    check("Birden fazla aday",route(replace(base,keys=(base.key,alt)))=="MORPH")
    check("Yanlış aday eşlemesi",route(replace(base,keys=(alt,)))=="MORPH")
    check("Yol yok",route(replace(base,key=None,keys=()))=="MORPH")
    check("Açık ad yolu",route(noun("çalışmasına",alt))=="MORPH")
    check("Aynı yazımda gözlenen yol",route(counts_by_form={**words,base.raw:{base.key:1}})=="MORPH")
    check("Farklı yol gözlemi",route(counts_by_form={**words,base.raw:{alt:1}})=="BPE")
    check("Sıklık yok",route(counts_by_form={})=="MORPH")
    check("Sıfır sıklık",route(counts_by_form={"çalışma":{bare:0}})=="MORPH")
    check("Bağımsız ad yerine eylem adı",route(counts_by_form={"çalışma":{key("çalış","VERB",[vn]):8}})=="MORPH")
    check("Çekimli kanıt destek sayılmaz",route(counts_by_form={"çalışma":{alt:3}})=="MORPH")
    check("Gövde uyumsuz",route(replace(base,raw="boyamasına"))=="MORPH")
    check("Kesme sınırı",route(replace(base,raw="Çalışma’sına"))=="MORPH")
    check("İkinci kişi",route(source("çalışmana","çalış",[vn,("POSS_2_SING","-"),dat]))=="MORPH")
    check("İyeliksiz",route(source("çalışmaya","çalış",[vn,dat]))=="MORPH")
    check("Olumsuz",route(source("çalışmamasına","çalış",[("NEG","-"),vn,p3,dat]))=="MORPH")
    check("Çatı",route(source("çalıştırmasına","çalış",[("CAUS","VERB"),vn,p3,dat]))=="MORPH")
    check("Yalın iyelik",route(source("çalışması","çalış",[vn,p3]))=="BPE")
    check("Diğer dış hâl",route(source("çalışmasını","çalış",[vn,p3,acc]))=="BPE")
    check("İnce ünlü",route(source("süzmesine","süz",[vn,p3,dat]),
          counts_by_form={"süzme":{key("süzme","NOUN",[]):1}})=="BPE")
    check("Yönelme grubu",family(base.key)=="dative")
    check("Diğer iyelik",family(key("çalış","VERB",[vn,p3,acc]))=="other_third")
    check("Diğer eylem adı",family(key("çalış","VERB",[vn,dat]))=="other")
    check("Ad kökü dışarıda",family(alt)==family(None)=="")
    def near(gap,g=1,j=1):
        a=SimpleNamespace(group=1,index=0,end=1)
        b=SimpleNamespace(group=g,index=j,start=1+len(gap))
        return adjacent("a"+gap+"b",a,b)
    check("Yatay boşluk",near(" ") and near("\t") and near("\u00a0"))
    check("Söz sınırı",not near(", ") and not near("\n") and not near(""))
    check("Öbek değişimi",not near(" ",2))
    check("Araya sözcük girmesi",not near(" ",j=2))
    example=dict(p565_state="correct",p565_ids="[1]",p566_state="correct",p566_ids="[1]",
                 previous="gained",subset="original",expected_ids="[1]",shadow_hit="True")
    v=counts([example],"p566")
    check("Korunan kimlikler",v["gained_kept"]==v["accepted"]==v["retained"]==1)
    v=counts([dict(example,p566_ids="[2]")],"p566")
    check("Aynı tür farklı kimlik",v["retained"]==v["accepted"]==v["gained_kept"]==0)
    v=counts([dict(example,p566_state="bpe",p566_ids="[3]")],"p566")
    check("Öneri ve çıktı ayrımı",v["lost"]==v["proposal"]==1 and v["accepted"]==0)
    v=counts([dict(example,p565_state="wrong",p566_state="bpe",previous="added_wrong",subset="")],"p566")
    check("Engelleme doğru kabul sayılmaz",v["fixed"]==1 and v["correct"]==v["retained"]==0)
    v=counts([dict(example,p565_state="bpe",p566_state="bpe",previous="blocked",subset="")],"p566")
    check("Korunan engel",v["blocked_kept"]==1 and v["fixed"]==0)
    return passed
