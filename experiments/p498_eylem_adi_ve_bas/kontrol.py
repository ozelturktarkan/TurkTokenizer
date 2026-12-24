"""Kullanıcının BASLAT.cmd koşusundaki küçük karşı örnekler."""
from copy import deepcopy
import json
from experiments.p497_ortak_dal_denetimi.bag import merge
from .bag import plain,align,project,views
from .hazirla import require
from .izler import specifications


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    specs=specifications()
    def key(root,start,*tags,end="NOUN"):
        return json.dumps([root,start,[[k,"-"] for k in tags],end])
    v=key("ölç","VERB","VN_MA")
    n=key("ölçme","NOUN")
    imper=key("ölç","VERB","POLARITY_NEG","TAM_IMP",end="VERB")
    adj=key("özel","ADJ",end="ADJ")
    a=key("alan","NOUN","POSS_3_SING","CASE_DAT")
    b=key("alan","NOUN","POSS_2_SING","CASE_DAT")
    c=key("alan","NOUN","CASE_ACC")
    plural=key("alan","NOUN","POSS_3_PLUR")
    cop=key("alan","NOUN","POSS_3_SING","COP_GENERAL","AGR_3_SING",end="VERB")
    rel=key("alan","NOUN","POSS_3_SING","CASE_LOC","REL_KI_ADJ",end="ADJ")
    p,h="s/0","s/1"
    def unit(pos,raw,keys):
        return dict(address=pos,raw=raw,keys=keys,complete=True,word=True)
    heads=[a,b,c,plural,cop,rel]
    words={p:unit(p,"ölçme",[v,n,imper,adj]),h:unit(h,"alanına",heads)}
    row=dict(position=p,keys=words[p]["keys"],raw="ölçme",role="aday",split="TRAIN",
             branches={"K08.2":[v,n]},applied=False)
    def opt(branch,pos,keys,right,paths):
        return dict(branch=branch,position=pos,keys=keys,anchor=right,heads=paths)
    item=dict(role="K08.2",anchor=h,heads=[a,b],supported=[v,n],peer=None,scope_open=False,
              alternatives=[opt("K08.2",p,[v],h,[a,b]),opt("K03.3",p,[n],h,[a])],risks=[],applied=False)
    def see(i=item,r=row,w=words,ex=()):
        return align(r,i,w,specs,ex)
    def changed(index,**kw):
        z=deepcopy(item)
        z["alternatives"][index].update(kw)
        return see(z)
    def single(head):
        z=deepcopy(item)
        z["heads"]=[head]
        for t in z["alternatives"]:
            t["heads"]=[head]
        return see(z)
    z=see()
    j=project(row,z,specs)
    sub=views(z,[v],specs)
    check("Eksiz ad",plain(n))
    check("Sıfat ayrımı",not plain(adj))
    check("Ekli ad",not plain(a))
    check("Eylem adı ayrı",not plain(v))
    check("İki seçenek",not z["issues"] and len(z["pairs"])==3)
    check("İki aday",j["state"]=="çoklu" and set(j["paths"])=={n,v})
    check("K08.2 yalnız eylem",j["evidence"][0]["valid"]==[v])
    check("Yanlış çapraz çift",(n,b) not in sub["birlikte"])
    check("Eylem denetimi",set(sub["eylem"])=={(v,a),(v,b)})
    check("Üçüncü kişi denetimi",set(sub["ucuncu"])=={(n,a),(v,a)})
    check("Bağımsız kesişim",sub["kesisim"]==sub["eylem"])
    check("Eksiz adın kaybı",(n,a) in sub["birlikte"] and (n,a) not in sub["eylem"])
    check("Çoğul iyelik",not single(plural)["issues"])
    check("Ek fiil",not single(cop)["issues"])
    check("İlgi eki",not single(rel)["issues"])
    check("Belirtme yetmez",single(c)["issues"])
    check("İkinci kişi eksiz ada geçmez",single(b)["issues"])
    check("Emir",changed(0,keys=[imper])["issues"])
    check("Yabancı baş",changed(1,anchor="u/1")["issues"])
    check("Yabancı sol üye",changed(1,position="u/0")["issues"])
    check("Başsız seçenek",changed(0,heads=[])["issues"])
    check("İzin dışı dal",changed(0,branch="K08.1")["issues"])
    check("Kayıtsız aday",changed(1,keys=[key("ölçüm","NOUN")])["issues"])
    check("Kayıtsız baş",changed(0,heads=[key("yer","NOUN","POSS_3_SING")])["issues"])
    check("Eksik kayıtta karantina",project(row,changed(0,keys=[]),specs)["state"]=="incele")
    check("Karantinada çift yok",not single(b)["pairs"])
    check("Kapsam uyuşmazlığı",see(dict(item,scope_open=True))["issues"])
    check("Kontrolü dışarıda tut",see(ex={h})["issues"])
    check("Ayrı bölüm",see(r=dict(row,split="CALIB"))["issues"])
    check("Yarım aday listesi",see(w={p:words[p],h:dict(words[h],complete=False)})["issues"])
    check("Eksik seçenek",see(dict(item,alternatives=item["alternatives"][:1]))["issues"])
    check("Kesişim kaydı",merge([j,dict(j,paths=[v])])==("daralma",[v]))
    check("Çelişki",merge([dict(j,paths=[n]),dict(j,paths=[v])])==("çelişki",[]))
    check("Karantina önceliği",merge([j,dict(j,state="incele",paths=[])])==("iz uyuşmazlığı",[]))
    peer="s/2"
    target="s/3"
    outer="s/4"
    m=key("çizim","NOUN")
    w={p:words[p],h:unit(h,"ve",[]),peer:unit(peer,"çizim",[m]),
       target:unit(target,"alanı",[a]),outer:unit(outer,"sorunları",[c])}
    partner=dict(position=peer,keys=[m],conjunction=h,outer=outer,outer_keys=[c])
    shared=dict(item,anchor=target,peer=partner,scope_open=True,supported=[v],heads=[a],
                alternatives=[opt("K08.2",p,[v],target,[a]),opt("K03.3",peer,[m],target,[a])])
    r=dict(row,branches={"K08.2":[v]})
    mixed=see(shared,r,w)
    check("Eşin ayrı adresi",not mixed["issues"] and mixed["peer"]==peer)
    check("Eşin yolu taşınmaz",project(r,mixed,specs)["paths"]==[v])
    check("Eş ayrı çift",views(mixed,[v],specs)["birlikte"]==[(v,a)] and len(mixed["pairs"])==2)
    check("Açık kapsam korunur",mixed["scope_open"])
    check("Bağlaç sırası",see(dict(shared,peer=dict(partner,conjunction=peer)),r,w)["issues"])
    check("Dış baş üyeliği",see(dict(shared,peer=dict(partner,outer_keys=[b])),r,w)["issues"])
    return passed
