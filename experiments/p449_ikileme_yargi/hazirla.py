"""P449 paketini hazırla. Yalnız kayıtlı TRAIN, CALIB girdileri ve makbuzlar."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p448_genis_zaman_ikileme.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p448_genis_zaman_ikileme"
RUN=PREV/"runs/20261218T192910592753Z"
PIN="3f0f66b36b132d061a9221e5aab974a00dcf9c871140b81f058e10b1bca31c01"
SPLIT="P448 · 40 TRAIN, dört CALIB, altı gelir adı ve 14 tasarım · geliştirme"
FILES=("__init__.py","BASLAT.cmd","run.py","hazirla.py","bag.py","izler.py","kontrol.py",
       "olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
       "girdiler.json","havuz.json","hedefler.json")


def pinned():
    sources={}
    def pin(f,h):
        require(f.resolve().is_relative_to(ROOT) and digest(f)==h,rel(f))
        sources[rel(f)]=h
    note=PREV/"kosu_inceleme_makbuzu.json"
    pin(note,PIN)
    proof=read(note)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(PREV/"preparation.json",proof["preparation_sha256"])
    rc=read(RUN/"receipt.json")
    prep=read(PREV/"preparation.json")
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P448" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==35
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P448 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P448 durumu")
    for directory,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),
                            (ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(directory/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (lock,LEDGER,CACHE,DELTA,CONTROLS,P416/"ortak.py",P416/"kurallar.json",
              ROOT/"typed_candidates_p21.py",ROOT/"context_p21.py",PREV/"bag.py",PREV/"hazirla.py",HERE.parent/"p443_sen_se_uzak_bas/izler.py",
              HERE.parent/"p443_sen_se_uzak_bas/preparation.json",CONTROLS.parent/"gozlem.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


# Yalnız karşılaştırma amacıyla yazılmış, bağımsız doğruluk iddiası taşımayan tasarımlar.
# None, kanıt yetersizliği nedeniyle bağlantıyı erteleme beklentisini gösterir.
DESIGNS=(
 ("Ad yüklemi","Kaleden iner inmez , çocuk parkta .","parkta"),
 ("Yer tamlayıcısı","Kaleden iner inmez , çocuk parkta ölmüştü .","ölmüştü"),
 ("Tek başına yer","Kaleden iner inmez , parkta .",None),
 ("Eksik öbek","Kaleden iner inmez , çocuk parkta ; çocuk ölmüştü .",None),
 ("Açıklanan nesne","Kaleden iner inmez her şeyi ; odanın ne durumda olduğunu , Gregor'un ne yediğini anlattı .","anlattı"),
 ("Tek yan cümle","Kaleden iner inmez her şeyi ; odanın ne durumda olduğunu anlattı .",None),
 ("Bağımsız yargı","Kaleden iner inmez her şeyi ; çocuk ölmüştü .",None),
 ("Önceki yargı","Kaleden iner inmez her şeyi anlattı ; çocuk ölmüştü .","anlattı"),
 ("Cümle sonu","Kaleden iner inmez her şeyi . Gregor'un ne yediğini , odanın ne durumda olduğunu anlattı .",None),
 ("Nesne sıralaması","Kaleden iner inmez bir taş , bir demir parçası alır .","alır"),
 ("Emir ve devamı","Pirinçler yumuşamaya başlar başlamaz sulu pilavı ocaktan alın , hemen kaldırın .","alın"),
 ("Sıfat ve ad","Kaleden iner inmez beklenmedik bir şekilde çıktı .","çıktı"),
 ("Sıralı çekim","Kız odaya girer girmez pencereye koşuyor , camı açıyor .","koşuyor"),
 ("İyelikli sıfat-fiil","Kaleden iner inmez hoşlanacağım birçok şey olduğunu anlamıştım .","anlamıştım"),
)


def inputs():
    data=read(PREV/"girdiler.json")
    prior=read(PREV/"kosu_incelemesi.json")
    plan=prior["next_proposal"]
    notes=read(PREV/"beklentiler.json")["items"]
    neg=read(PREV/"ayri_kontrol.json")["items"]
    require(len(data)==50 and len(notes)==44 and len(neg)==6 and set(data)==set(notes)|set(neg),"P448 kayıtları")
    require(plan["phase"]=="P449" and plan["deferred"]==["S16","S21"] and
            plan["predicate_review"]==["S01","S03","S10","S15","S20"] and
            prior["run"]==RUN.name and prior["progress"]["awaiting_direct_test"]==53,"P448 incelemesi")
    bank={}
    for x in lines(RUN/"izler.jsonl"):
        for u in x["units"]:
            if u["origin"] is None:
                continue
            row={k:u[k] for k in ("keys","complete","origin")}
            require(bank.setdefault(u["raw"],row)==row,u["raw"])
    require(len(bank)==608,"P448 yüzey envanteri")
    design={}
    for i,(label,text,target) in enumerate(DESIGNS,1):
        code=f"D{i:02}"
        require(text not in data.values() and code not in data,code)
        require(all(w in bank or w in (".",",",";") for w in text.split()),text)
        require(target is None or text.split().count(target)==1,code)
        data[code]=text
        design[code]=dict(label=label,target=target,start=None if target is None else text.index(target))
    require(len(design)==14,"Ayrı tasarımlar")
    selected={q["sid"]:c for c,q in notes.items() if q["domain"]=="ana" and q["split"]=="TRAIN"}
    ledger=defaultdict(list)
    for u in subset(LEDGER,set(selected)):
        ledger[selected[u["address"].split("/")[0]]].append(u)
    require(len(ledger)==len(selected)==35,"P435 ana TRAIN")
    gold={}
    for c,units in ledger.items():
        require(" ".join(u["raw"] for u in units)==data[c],c)
        start=0
        gold[c]={}
        for u in units:
            gold[c][str(start)]={k:u[k] for k in ("raw","address","gold_key")}
            start+=len(u["raw"])+1
    for c,x in prior["predicate_comparison"]["rows"].items():
        require(any(v["address"]==x["address"] and json.loads(v["gold_key"])==x["key"]
                    for v in gold[c].values() if v["gold_key"]),c)
    # Adresler yalnız iz dosyası kapandıktan sonra kullanılır.
    wanted={"S01":"duydu","S03":"okşayacaktı","S10":"alır","S15":"koşuyor","S16":"istiyorlardı","S20":"anlamıştım","S21":"Hamamı'nda"}
    require(set(wanted)==set(plan["deferred"]+plan["predicate_review"]),"Yedi karşılaştırma")
    anchors={}
    for c,word in wanted.items():
        locs=[int(p) for p,v in gold[c].items() if int(p)>notes[c]["second"] and v["raw"]==word]
        require(len(locs)==1,c)
        anchors[c]=dict(start=locs[0],raw=word)
    return data,bank,dict(phase="P449",deferred=plan["deferred"],review=plan["predicate_review"],anchors=anchors,
                          design=design,gold=gold,agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,bank,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("havuz.json",bank),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P449.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    inv=dict(read(PREV/"preparation.json")["inventory"],surfaces=len(bank),design=len(notes["design"]),
             predicate_review=notes["review"],deferred=notes["deferred"],source_texts=len(notes["gold"]))
    obj=dict(phase="P449",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P449",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P449",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
