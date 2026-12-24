"""Başlatıcı öncesi kurmaca karar, sınır, kimlik ve rapor denetimleri."""
from experiments.p543_kontrollu_a3.dosya import require
from experiments.p225_blind_paths.score import outcome,prediction
from .karar import dev_state,canonical,evidence,decision,web_one,dev_one,archived_web,panel_case
from .olcum import panel_counts,measure,changed,compare,flat
from .hazirla import ARMS,pack,A1,WORDS
from .veri import address

def tests(cfg):
    passed=[]
    def check(name,value):
        require(value and name not in passed,name)
        passed.append(name)
    check("Üç kol",set(cfg["models"])==set(ARMS))
    check("Tek A1",all(v["a1"]==A1 for v in cfg["models"].values()))
    check("Üç ayrı kapı",len({v["a2"] for v in cfg["models"].values()})==3)
    check("P561 ve P562 çifti",all(cfg["models"][a]["a3"].startswith("P561:"+a+":")
           and cfg["models"][a]["a2"].startswith("P562:"+a+":") for a in ("A","B")))
    check("Sabit eşikler",all(0<cfg["thresholds"][a]<1 for a in ("A","B")))
    check("Ayrı paneller",sum(WORDS.values())==28450 and cfg["panel"]["kept_target"]==489)
    check("Kapsam",not any(cfg[k] for k in ("training_applied","calibration_applied","threshold_search",
                                          "sealed_test_used","production_changed")))
    gold=["ev","NOUN",[],"NOUN"]
    key=pack(gold)
    check("Anahtar",canonical(key)==canonical(gold))
    check("Boş anahtar",canonical(None) is None)
    check("DEV doğru",dev_state(True,True,key,key)=="correct")
    check("DEV yanlış",dev_state(True,True,key,"diğer")=="wrong")
    check("DEV puan dışı",dev_state(True,False,key,None)=="unknown")
    check("DEV BPE",dev_state(False,True,key,key)=="bpe")
    check("Belirsiz BPE",dev_state(False,False,key,None)=="bpe")
    s=dict(start=0,end=2,chosen=key,chosen_ids=[3521],ids=[3521],route="MORPH",
           reason="pass",keys=[key],complete=True,prob=.99,risk=.99)
    refuse=dict(s,route="BPE",ids=[12,13],reason="P562_BELOW_THRESHOLD")
    check("Aday var",evidence(s,key)=="present")
    check("Aday yok",evidence(s,"diğer")=="absent")
    check("Arama eksik",evidence(dict(s,complete=False),"diğer")=="incomplete")
    check("Etiket eksik",evidence(s,None)=="unresolved_or_unaligned")
    check("Hizalama eksik",evidence(None,key)=="unresolved_or_unaligned")
    word=dict(sentence="s",start=0,end=2,raw="ev",key=gold,root_id=3521,root_key=gold[:2],full_ids=[3521])
    prediction0=prediction(archived_web([s]),word)
    check("Web tam yol",outcome(prediction0,word,"full")=="correct")
    check("Web kök türü",outcome(prediction0,dict(word,root_key=["ev","VERB"]),"root")=="wrong")
    check("Web fiziksel kök",outcome(prediction0,dict(word,root_id=3522),"root")=="wrong")
    check("Web fiziksel yol",outcome(prediction0,dict(word,full_ids=[3522]),"full")=="wrong")
    check("Web belirsiz",outcome(prediction0,dict(word,full_ids=None),"full")=="unresolved")
    check("Web geri dönüş",prediction(archived_web([refuse]),word)["route"]=="BPE")
    parts=[dict(s,end=1),dict(refuse,start=1)]
    partial,_=web_one(word,parts,archived_web(parts),"A")
    check("Kısmi kabul",partial["state"]=="wrong" and partial["route"]=="PARTIAL")
    split=dev_one(dict(P185={},runtime_status="SPLIT_SOURCE_TOKEN",overlapping_units=[0,1]),parts,"B")
    check("DEV bölünmüş",split["state"]=="split" and split["part_morph"])
    right,_=web_one(word,[s],archived_web([s]),"A")
    rejected,_=web_one(word,[refuse],archived_web([refuse]),"A")
    check("Öneri doğru",right["proposal_match"] and not right["correct_rejected"])
    check("Eşik reddi",rejected["correct_rejected"] and rejected["threshold_rejected"])
    check("Yanlış fiziksel öneri",not decision(refuse,[refuse],"BPE","bpe","bpe",key,[3522])["correct_rejected"])
    addr=address("P225","s",0,2)
    ref=dict(panel="P225",sentence="s",raw="ev",document="x",reference=key)
    item=dict(ref,address=addr,full_ids=[3521],a1="present",known=True,root_known=True,
              states={"P185":right,"A":rejected,"B":right})
    historical=dict(ref,web_ids=[3521],p185=key,ids=[3521],subset="original",expected_ids=[3521],
                    context="ev",proposed=key)
    case=panel_case(item,historical)
    check("Korunan kimlik",case["B_same_ids"] and case["B_result"]=="retained")
    check("Kayıp ve ret",case["A_result"]=="lost_bpe" and case["A_right_bpe"])
    check("Öneri kabulden ayrı",panel_counts([case],"A")["target_proposal"]==1 and panel_counts([case],"A")["correct"]==0)
    check("Değişim",changed(item) and flat(item)["changed"])
    check("Aynı çıktı",not changed(dict(item,states={a:right for a in ARMS})))
    check("Doğru kabul",measure([item],"B","full")["correct"]==1)
    check("Boş kabul paydası",measure([item],"A","full")["agreement"] is None)
    check("Kökte ret ölçülmez",measure([item],"A","root")["correct_rejected"] is None)
    doc={"x":{a:measure([item],a,"full") for a in ARMS}}
    q=compare([item],doc,"full",dict(seed=563,replicates=8))
    check("Fark yönü",q["A-P185"]["delta"]["correct"]["net"]==-1 and q["B-A"]["delta"]["correct"]["net"]==1)
    check("Eşlenmiş belge",q["B-A"]["delta"]["bpe"]["ci"]==[-1.,-1.])
    return passed
