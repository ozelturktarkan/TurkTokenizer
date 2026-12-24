"""Kullanıcı başlattığında, TRAIN sayımından önce çalışır."""
from copy import deepcopy
from experiments.p507_lik_yumusamasi.kontrol import tests as previous_tests
from .bag import (fold,key,catalog,lexicons,old_index,trace_form,context,block,unseen,
                  comparison,effects,opportunity)
from .hazirla import REGISTRY,read,require


def tests():
    passed=[]
    def check(name,ok):
        require(ok and name not in passed,name)
        passed.append(name)

    check("P507 fiziksel sınır ve koruma paketi",len(previous_tests())==48)
    queries={"sözlük","birlik","evlik"}
    entries=[dict(root="sözlük",pos="NOUN",ids=["1"],flags=["0"]),
             dict(root="birlik",pos="NOUN",ids=["2"],flags=["1"])]
    typed,extra=lexicons(entries,queries,[
        ("sözlük","NOUN",3),("evlik","NOUN",4),("birlik","NOUN",5),("GENÇLİK","NOUN",6),
        ("gençlik","NOUN",7),("gençlik","PROPN",8),("ev","NOUN",9),("sıcaklık","ADJ",10)])
    check("TDK tür ve özel ad engeli",not any(w in queries for w,_ in extra))
    check("Yalnız bağımsız ad",set(extra)=={("gençlik","NOUN")})
    check("Aynı madde çoklu kimlik",extra["gençlik","NOUN"]==dict(ids=["6","7"],flags=["?"]))
    check("Türe göre kaynak",set(typed)=={("sözlük","NOUN"),("birlik","NOUN")})
    pairs=catalog(read(REGISTRY)["records"])
    def make(root,kind,hard):
        mid="N_NESS_PLACE" if kind=="NOUN" else "A_NESS"
        p=next(t for t in pairs.values() if t["hard"]==hard and t["mid"]==mid)
        tail={"lık":"ı","lik":"i","luk":"u","lük":"ü"}[hard]
        rest=[["CASE_ACC","-"]]
        original=key([root,kind,[[mid,"NOUN"]]+rest,"NOUN"])
        expected=key([root+hard,"NOUN",rest,"NOUN"])
        parts=[dict(kind="ROOT",surface=root),
               dict(kind="AFFIX",surface=p["soft"],record_id=p["soft_id"],morpheme_id=mid),
               dict(kind="AFFIX",surface=tail,record_id="son",morpheme_id="CASE_ACC")]
        analysis=dict(analysis_id="1",morpheme_ids=[mid,"CASE_ACC"],record_ids=[p["soft_id"],"son"])
        path=dict(key=original,parts=parts,registry_analysis=analysis)
        row=dict(raw=root+p["soft"]+tail,search_complete=True,paths=[path,deepcopy(path)])
        before=deepcopy(row)
        info=trace_form(row,pairs,queries,typed|extra,old_index(typed|extra))
        require(row==before and info["keys"]==[original],"Aday değişti")
        return info,original,expected

    info,orig,goal=make("genç","ADJ","lik")
    match=effects(info,goal,orig,set())
    check("P21 karşılaştırması",match["p21_aligned"] and not match["tdk_supported"])
    check("Hedef ham yolda yok",match["added_hit"] and match["chosen_hit"] and not match["retained"])
    check("İki uç da yeni",match["new_pair_added_hit"])
    check("Tanıdık tabanı ayır",not effects(info,goal,orig,{"genç"})["new_pair_supported"])
    check("Tanıdık adı ayır",not effects(info,goal,orig,{"gençlik"})["new_pair_supported"])
    guard=effects(info,orig,orig,set())
    check("Doğru seçim yerinde",guard["retained"] and guard["correct"])
    check("Yinelemeli yol tek rakip",guard["rival_count"]==1 and guard["from_choice"])
    check("Yerine yazma riski",guard["rewrite_risk"] and not guard["aligned"])
    check("Adayda zaten var",effects(dict(info,keys=[orig,goal]),goal,None,set())["native_hit"])
    existing=effects(dict(info,prior=[(orig,goal)]),goal,None,set())
    check("P506 önceden açıklıyor",existing["prior_hit"] and existing["existing_only"] and not existing["added_hit"])
    check("Ayrı kaynak yolu",comparison({("b","v")},{"a","b"},set(),"a","a")["rival"])
    check("Dolaylı rakip",not comparison({("b","v")},{"a","b"},set(),"a","a")["from_choice"])
    check("Birlikte rakip ve hedef",comparison({("a","v"),("b","t")},{"a","b"},set(),"t","a")["mixed"])
    check("Yalnız başka aday",comparison({("b","t")},{"a","b"},set(),"t","a")["other_only"])
    check("Önerisiz konum",not comparison({("b","t")},{"a","b"},set(),"t",None)["other_only"])
    check("Boş küme",not comparison(set(),set(),set(),"t",None)["aligned"])
    direct,x,y=make("söz","NOUN","lük")
    check("TDK ad kaydı",effects(direct,y,x,set())["tdk_aligned"])
    protected,x,y=make("bir","NOUN","lik")
    check("Özel ad korunuyor",effects(protected,y,x,set())["blocked"])
    missing,x,y=make("ev","NOUN","lik")
    m=effects(missing,y,x,set())
    check("Tür yoksa tanı düzeyi",m["uncovered"] and m["missing_shape"] and not m["aligned"] and not m["unqueried"])
    unknown,x,y=make("dar","ADJ","lık")
    check("Yeni sözcükte kayıt yok",effects(unknown,y,x,set())["unqueried"])
    check("Hedef yüzey taraması",opportunity("DARLIĞI",y) and not opportunity("darlıkta",y))
    check("Yalnız doğru sözcük türü",not opportunity("darlığı",key(["darlık","ADJ",[],"ADJ"])))
    check("Kök ayrımı",not opportunity("darlığı",x))
    check("Türkçe katlama",fold("KIŞLIK")==fold("kışlık"))
    w=("bir","dar","yer")
    ban=dict(address={"s/1"},signature={"k"},sentence={w},window={context(w,1)})
    check("Asıl adres önce",block("s/1",0,"k",w,1,ban)=="P507")
    check("Ortak imza",block("t/1",1,"k",("a","b"),1,ban)=="ortak_cümle")
    check("Ortak cümle",block("t/1",1,"v",w,1,ban)=="ortak_cümle")
    wide=tuple("abcdefgh")
    ban["window"].add(context(wide,4))
    check("Üçer komşu",block("t/4",1,"v",tuple("Xbcdefgh"),4,ban)=="ortak_pencere")
    check("Farklı komşu",not block("t/1",1,"v",("yeni","dar","yer"),1,ban))
    check("Çapraz bölüm",block("t/1",-1,"v",("yeni","dar","yer"),1,ban)=="çapraz")
    fresh=dict(overlap=False,reference={"lemma":False},positive={"lemma":False},pool={"lemma":False})
    check("P436 üç geçmiş",unseen(fresh))
    check("Gözlenmiş aday",not unseen(dict(fresh,pool={"lemma":True})))
    check("Bağlam çakışması veya kayıt yok",not unseen(dict(fresh,overlap=True)) and not unseen(None))
    return passed
