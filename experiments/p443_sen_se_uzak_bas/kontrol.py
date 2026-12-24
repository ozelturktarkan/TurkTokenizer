"""Küçük yapısal sınamalar. Ölçüm paydasına girmez."""
import json
from .bas import analyze, governor, role, route
from .hazirla import require


def tests():
    done=[]
    def check(name,value):
        require(value,name)
        done.append(name)
    def key(root,pos,*seq,end=None):
        return json.dumps([root,pos,[[a,"-"] for a in seq],end or pos],separators=(",",":"))
    gen=lambda w:key(w,"PRON","CASE_GEN")
    p2="POSS_2_SING"
    p3="POSS_3_SING"
    acc="CASE_ACC"
    own=[gen("sen"),key("x","NOUN","CASE_GEN")]
    noun=key("nesne","NOUN")
    head=key("nesne","NOUN",p2,acc)
    other=key("nesne","NOUN",p3,acc)
    mod=key("nitelik","ADJ")
    obj=key("o","PRON",acc)
    rel=key("yap","VERB","PART_DIK",p2,end="ADJ")
    rel2=key("yap","VERB","PART_DIK","ZERO_NOUN",p2,end="NOUN")
    imp=key("yap","VERB","TAM_IMP","AGR_2_SING")
    verb=key("yap","VERB","TAM_PAST","AGR_3_SING")
    emph=[key("z","PRON"),key("z","PRON",p3)]
    def find(*seq,mode="full"):
        return analyze([own,*seq])["modes"][mode]
    check("Yalın zamir ilgi değil",not governor(emph[0]))
    check("Ad ilgi zamir değil",not governor(own[1]))
    check("Üçüncü kişi kapsam dışı",not governor(gen("o")))
    check("Birinci kişi",governor(gen("ben"))=="POSS_1_SING")
    check("Çoğul",governor(gen("siz"))=="POSS_2_PLUR")
    check("Kişi çelişkisi",analyze([own+[gen("ben")],[head]])["status"]=="uncertain_owner")
    check("Aday eksikliği",analyze([own,[],[head]])["status"]=="incomplete")
    check("Ad rakibi kayıtlı",analyze([own,[other]])["rivals"]==[[1,own[1],other]])
    check("Rakipten zamir çifti türetme",not find([other]))
    check("Bitişik",find([head,other],mode="direct")==[[1,own[0],head]])
    check("Yinelenen yol",len(find([head,head]))==1)
    check("Niteleyici",find([mod,other],[head],mode="plain")==[[2,own[0],head]])
    check("İç ad",bool(find([noun],[head],mode="plain")))
    check("Bitişik koşulu",not find([mod],[head],mode="direct"))
    check("Çekimli sınır",not find([verb,mod],[head]))
    check("Bağlaç",not find([key("x","CONJ"),mod],[head]))
    check("Emir tek başına geçilmez",not find([imp,mod],[head]))
    check("Pekiştirme tanığı",route([role(emph)])=="emphasis")
    check("Kökler farklı",not find([emph[0],key("y","PRON",p3)],[head]))
    check("Pekiştirme ayrı",not find(emph,[head],mode="plain"))
    check("Emirle yarışan sıfat",find(emph,[imp,mod],[head])==[[3,own[0],head]])
    check("Sıfat tanığı gerekli",not find(emph,[imp,noun],[head]))
    check("Nesne önünde ad",not find([obj],[head]))
    check("Fiilimsi için sağ ad gerekli",not find([obj],[rel]))
    check("Fiilimsi önünde nesne gerekli",not find([mod],[rel],[noun]))
    check("Çekimli fiil üzerinden geçme",not find([verb,obj],[rel],[noun]))
    check("İki fiilimsi yolu bir baş",len(find([obj],[rel,rel2],[noun]))==2)
    check("Sıfat-fiil ayrı",not find([obj],[rel],[noun],mode="emphasis"))
    check("Yanlış kişi",not find([obj],[key("yap","VERB","PART_DIK",p3,end="ADJ")],[noun]))
    check("İç iyeliği taşıma",not find([key("x","NOUN",p2,"REL_KI","ZERO_NOUN")]))
    check("Birden fazla baş korunur",{v[0] for v in find([head,mod],[head])}=={1,2})
    return done
