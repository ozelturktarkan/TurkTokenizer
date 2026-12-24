"""P457 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p456_nesne_hali.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p456_nesne_hali"
RUN=PREV/"runs/20261218T222331570743Z"
PIN="905569dcbcf5bf8b0c22f440987439ccbbcc8caab1dc5c8d2bfaaef2b6de872b"
SPLIT="P457 · 6 TRAIN konumu ve 1 ayrı kontrol · K05.1, K05.2 ve K05.3"
BASE=HERE.parent/"p453_arac_adi/runs/20261218T213114182817Z/izler.jsonl"
FILES=("__init__.py","BASLAT.cmd","run.py","hazirla.py","bag.py","izler.py","kontrol.py",
       "olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
       "girdiler.json","hedefler.json")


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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P456" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==51
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P456 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P456 durumu")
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
    require(rel(HERE.parent/"p448_genis_zaman_ikileme/izler.py") in sources,"Aday okuyucu")
    for path in (BASE,PREV/"girdiler.json",PREV/"hedefler.json",PREV/"kosu_incelemesi.json",
                 RUN/"result.json",RUN/"izler.jsonl",P416/"kontrol_yazim.json",P416/"kontrol_aday_eksigi.json"):
        require(rel(path) in sources,rel(path))
    return sources


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P457" and plan["branches"]==["K05.1","K05.2","K05.3"],"P456 önerisi")
    data=read(PREV/"girdiler.json")
    prior=read(PREV/"hedefler.json")
    records=list(lines(BASE))
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in records for u in r["units"]}
    require(len(records)==len(data)==84 and len(old)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records) and
            all(t["kept"]==units[k]["keys"] and not t["applied"] for k,t in old.items()),"P453 ve P456")
    selected={q["position"] for q in plan["positions"]}
    control=plan["genitive_control"]
    require(selected=={k for k,t in old.items() if len(t["selected"])>1}==set(review["multiple_targets"])
            and len(selected)==len(plan["positions"])==6 and control not in selected and
            control==plan["control_position"]["position"] and len({k.split("/")[0] for k in selected})==5,"Altı konum")
    reserved={r["position"] for g in ("yazim","aday_eksigi") for r in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(reserved)==55 and (selected|{control}).isdisjoint(reserved|set(prior["controls"])|
            set(plan["separate"]+plan["extra_controls"]+plan["p454_keep_matches"]+plan["p454_keep_deferred"])),"Kontroller")
    book={r["address"]:r for r in subset(LEDGER,{k.split("/")[0] for k in selected|{control}})}
    def target(q):
        pos=q["position"]
        u,t,r=units[pos],old[pos],book[pos]
        require(q["sid"]==pos.split("/")[0] and r["raw"]==u["raw"]==q["raw"] and r["role"]=="ranker_fit"
                and u["start"]==q["start"] and r["complete"] and u["complete"] and r["eligible"]
                and r["candidates"]==q["candidates"]==len(u["keys"]) and r["gold_key"] in t["selected"] and
                t["form"]=="iyelik_belirtme" and t["role"]=="nesne_adayi" and t["action"] and t["left"],pos)
        action=t["action"]["position"]
        left=t["left"]["position"]
        require(book[action]["gold_key"] in t["action"]["keys"] and book[left]["gold_key"] in units[left]["keys"],pos)
        if pos==control:
            require(t["relation"]=="ilgi" and t["left"]["raw"]=="tarihin" and t["selected"]==[r["gold_key"]],"İlgi kontrolü")
        else:
            require(t["selected"]==plan["prior_ambiguity"][pos] and len(t["selected"])==3,pos)
        return dict(**q,source=r["gold_key"],signature=r["signature"],previous=t["selected"],
                    group="kontrol" if pos==control else "ana",left=left,left_source=book[left]["gold_key"],
                    action=action,action_source=book[action]["gold_key"])
    items={q["position"]:target(q) for q in plan["positions"]}
    guard=target(plan["control_position"])
    require(Counter(q["raw"] for q in items.values())=={"verilerini":5,"dosyalarını":1}
            and guard["raw"]=="verilerini" and len({q["signature"] for q in items.values()})==5,"Kapsam")
    baseline={k:plan[k] for k in ("keep_matches","keep_unique","keep_recovered","keep_structure","source_review",
              "p455_keep_matches","p455_keep_unique","separate","p454_keep_matches","p454_keep_unique",
              "p454_keep_deferred","extra_controls","left_review","boundary_review")}
    require([len(v) for v in baseline.values()]==[12,9,4,17,5,10,5,2,36,27,1,2,3,2] and
            set(baseline["keep_structure"])==set(prior["items"]) and len(prior["controls"])==49,"Önceki gruplar")
    return data,dict(phase="P457",items=items,genitive_control=guard,controls=prior["controls"],
                     baseline=baseline,agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P457.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),genitive_control=1,constructed=18,baseline={k:len(v) for k,v in notes['baseline'].items()},groups=dict(Counter(r['group'] for r in rows)),forms=dict(Counter(r["raw"] for r in rows)),controls=len(notes["controls"]),
             separate=dict(Counter(r["status"] for r in notes["controls"].values())),
             records=len(data),target_records=len({r['sid'] for r in rows}),
             main_signatures=len({r["signature"] for r in rows}),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P457",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P457",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P457",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
