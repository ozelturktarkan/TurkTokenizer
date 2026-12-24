"""Kullanıcı başlatınca yapılan ağsız kayıt, sınır ve karşılaştırma sınamaları."""
import json
from copy import deepcopy
from .bag import catalog,inspect_path,key
from .hazirla import REGISTRY,read,require
from .olcum import compare,counts


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)
    def rejects(records):
        try:
            catalog(records)
        except ValueError:
            return True
        return False

    records=read(REGISTRY)["records"]
    pairs=catalog(records)
    ids={v["id"]:v for v in records}
    by={(p["mid"],p["hard"]):p for p in pairs.values()}
    check("Sekiz k ve ğ çifti",len(pairs)==8 and len(by)==8)
    check("Ayrı kimlikler",len({p[k] for p in pairs.values() for k in ("soft_id","hard_id")})==16)
    check("Adın dört yüzeyi",{s for m,s in by if m=="N_NESS_PLACE"}=={"lık","lik","luk","lük"})
    check("Sıfatın dört yüzeyi",{s for m,s in by if m=="A_NESS"}=={"lık","lik","luk","lük"})
    sample=by["N_NESS_PLACE","lik"]
    soft,firm=ids[sample["soft_id"]],ids[sample["hard_id"]]
    check("Tek başına ğ",rejects([soft]))
    check("Tek başına k",rejects([firm]))
    check("Yinelenen kayıt",rejects([soft,firm,dict(firm)]))
    check("Aynı kimlik",rejects([soft,dict(firm,id=soft["id"])]))
    check("Sınıf farklı",rejects([firm,dict(soft,class_tag="siE")]))
    check("Başka ünlü",rejects([soft,dict(firm,surface="lük")]))
    check("Devam koşulu yanlış",rejects([firm,dict(soft,right_constraints=firm["right_constraints"])]))
    check("Çıkış türü yanlış",rejects([firm,dict(soft,output_pos=["ADJ"])]))
    check("Giriş türü farklı",rejects([firm,dict(soft,input_pos=["ADJ"])]))
    check("Ünlü kümesi farklı",rejects([firm,dict(soft,phonological_contexts=[])]))
    check("Ayrı morfem",rejects([firm,dict(soft,morpheme_ids=["A_NESS"])]))
    check("Başka ek dışarıda",not catalog([dict(soft,morpheme_ids=["FOR"])]))

    def make(stem="ev",hard="lik",mid="N_NESS_PLACE",tail="i",last="CASE_ACC",chain=False):
        p=by[mid,hard]
        root="iş" if chain else stem
        events=[]
        parts=[dict(kind="ROOT",surface=root)]
        def put(event,out,surface,rid):
            events.append([event,out])
            parts.append(dict(kind="AFFIX",morpheme_id=event,surface=surface,record_id=rid))
        if chain:
            put("N_AGENT","NOUN","çi","agent")
        put(mid,"NOUN",p["soft"],p["soft_id"])
        if tail:
            put(last,"-",tail,"end")
        info=dict(analysis_id="test",morpheme_ids=[a["morpheme_id"] for a in parts[1:]],
                  record_ids=[a["record_id"] for a in parts[1:]])
        k=key([root,"ADJ" if mid=="A_NESS" else "NOUN",events,"NOUN"])
        return dict(key=k,parts=parts,registry_analysis=info)
    def raw(p):
        return "".join(t["surface"] for t in p["parts"])
    def lex(w,kind="NOUN",flag="0"):
        return {(w,kind):dict(ids=["11"],flags=[flag])}
    def scan(p,w="evlik",kind="NOUN",flag="0"):
        return inspect_path(raw(p),p,pairs,lex(w,kind,flag))
    def views(p,w="evlik",kind="NOUN",flag="0"):
        return [v["view"] for v in scan(p,w,kind,flag) if v["view"]]
    def changed(p,at,**fields):
        q=deepcopy(p)
        q["parts"][at].update(fields)
        return q
    def event(p,n,mid,out):
        q=deepcopy(p)
        parts=json.loads(q["key"])
        parts[2][n]=[mid,out]
        q["key"]=key(parts)
        q["parts"][n+1]["morpheme_id"]=mid
        q["registry_analysis"]["morpheme_ids"][n]=mid
        return q

    x=make()
    saved=deepcopy(x)
    expect=key(["evlik","NOUN",[["CASE_ACC","-"]],"NOUN"])
    check("Doğrudan ğ kaydı",views(x)==[expect] and not scan(x)[0]["rules"])
    check("Dört ünlü iki aile",all(views(make(stem,s,m,v),stem+s)
          for m in ("N_NESS_PLACE","A_NESS") for stem,s,v in
          (("taş","lık","ı"),("ev","lik","i"),("yol","luk","u"),("göz","lük","ü"))))
    check("Türkçe büyük harf",views(changed(make("EV"),1,surface="LİĞ"))==[expect])
    check("İki yapım",views(make(chain=True),"işçilik")==[key(["işçilik","NOUN",[["CASE_ACC","-"]],"NOUN"])])
    check("İki yapımda gerçek sınır",scan(make(chain=True),"işçilik")[0]["cut"]==2)
    check("Bağımsız tür yok",not views(x,kind="ADJ"))
    check("Özel ad koruması",not views(x,flag="1"))
    check("Bilinmeyen özel alan saklanır",views(x,flag="?")==[expect] and scan(x,flag="?")[0]["flags"]==["?"])
    check("Sözlük dışı",not views(x,"ev"))
    check("Sözcük sonunda ğ",not views(make(tail="")))
    check("Ünsüz önünde ğ",not views(make(tail="de",last="CASE_LOC")))
    check("Ünlü uyumu",not views(make(stem="taş"),"taşlik"))
    check("Sert kayıt tek başına yetmez",not views(changed(x,1,record_id=sample["hard_id"])))
    hard=changed(x,1,record_id=sample["hard_id"])
    hard["registry_analysis"]["record_ids"][0]=sample["hard_id"]
    check("Sert kimlikle yumuşak yazım",not views(hard))
    check("Farklı fiziksel yüzey",not views(changed(x,1,surface="lığ"),"evlık"))
    check("Sözlükteki rastgele ğ",not views(changed(x,1,surface="ğ"),"evk"))
    check("Yanlış ham metin",not inspect_path("evliği!",x,pairs,lex("evlik")))
    check("Ek kimliği ve türü farklı",not views(event(x,0,"A_NESS","NOUN")))
    check("Görünmeyen sahiplik",not views(dict(x,inherited_events=[1])))
    check("Özel kök",not views(dict(x,key=key(["ev","PROPN",json.loads(x["key"])[2],"NOUN"]))))
    check("Yerleşim engeli",not views(changed(x,1,kind="LAYOUT")))
    check("Sayıyı yutma",not views(event(make(chain=True),0,"NUMBER_PL","-"),"işçilik"))
    check("İyeliği yutma",not views(event(make(chain=True),0,"POSS_3_SING","-"),"işçilik"))
    check("Hâli yutma",not views(event(make(chain=True),0,"CASE_LOC","-"),"işçilik"))
    check("Sonraki iyelik korunur",json.loads(views(make(last="POSS_3_SING"))[0])[2]==[["POSS_3_SING","-"]])
    check("Kökü değiştirme",x==saved)
    base=dict(address="z/1",raw=raw(x),previous=x["key"],target=expect,group="sinir",document="z",
        root="evlik",pos="NOUN",aligned="False",other_only="False",other_matches="0",
        reason="açık",context="örnek",source="kaynak",old="önceki")
    nodes={x["key"]:dict(links=[])}
    record,_=compare(base,nodes,scan(x),True)
    check("Yeni eşleşme",record["added_selected"] and record["match_changed"] and record["evidence"])
    original=dict(view=expect,tier="dar")
    same,_=compare(dict(base,aligned="True"),{x["key"]:dict(links=[original])},scan(x),False)
    check("Çifte sayma yok",not same["any_change"] and not same["added_selected"])
    miss,_=compare(dict(base,target="başka"),nodes,scan(x),False)
    check("Yeni görünüm ayrı",miss["any_change"] and not miss["match_changed"])
    alt,_=compare(dict(base,previous="diğer"),dict(nodes,diğer=dict(links=[])),scan(x),False)
    check("Yalnız alternatif",alt["alt_changed"] and not alt["selected_after"] and alt["new_alts"]==1)
    check("Kayıp yok",counts([record,same,miss,alt])["lost"]==0)
    empty,_=compare(dict(base,previous=""),{},[],False)
    check("Boş küme",not empty["any_change"] and not empty["visible"])
    return passed
