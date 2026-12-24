"""P454 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p453_arac_adi.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p453_arac_adi"
RUN=PREV/"runs/20261218T213114182817Z"
PIN="c4b22191745f408fbe62b4738816379b1d76c869c9f1a7aec628bfde41763509"
SPLIT="P454 · 37 TRAIN konumu ve 49 ayrı kontrol · P453 izleri"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P453" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==36
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P453 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P453 durumu")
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
    for path in (PREV/"girdiler.json",PREV/"hedefler.json",PREV/"kosu_incelemesi.json",
                 RUN/"result.json",RUN/"izler.jsonl",P416/"kontrol_yazim.json",P416/"kontrol_aday_eksigi.json"):
        require(rel(path) in sources,rel(path))
    return sources


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P454" and plan["branches"]==["K19.1"],"P453 önerisi")
    data=read(PREV/"girdiler.json")
    notes=read(PREV/"hedefler.json")
    main=notes["items"]
    controls=notes["controls"]
    summary=read(RUN/"result.json")
    old={r["position"]:r for r in summary["rows"]+summary["controls"]["rows"]}
    require(len(main)==37 and len(controls)==49 and set(main).isdisjoint(controls)
            and set(main)=={r["position"] for r in plan["positions"]}
            and set(controls)=={r["position"] for r in plan["empty"]+plan["root_gap"]}
            and len(old)==86 and len(data)==84,"P453 kapsamı")
    records=list(lines(RUN/"izler.jsonl"))
    traces={t["position"]:t for rec in records for t in rec["traces"]}
    units={u["address"]:u for rec in records for u in rec["units"]}
    require(len(records)==84 and len(traces)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records),"Metinler")
    groups={k:set(plan[k]) for k in ("deferred","boundary","keep_matches","keep_unique")}
    require(list(map(len,groups.values()))==[13,1,23,16] and groups["keep_unique"]<=groups["keep_matches"]
            and set.union(*groups.values())==set(main),"P453 karşılaştırması")
    for pos,q in {**main,**controls}.items():
        r,t=old[pos],traces[pos]
        require(t["kept"]==units[pos]["keys"] and t["raw"]==r["raw"]==q["raw"] and
                q["start"]==t["start"] and data[q["sid"]][slice(*q["span"])]==q["name"]
                and r["status"]==q["status"] and not t["applied"] and not r["applied"],pos)
        if pos in main:
            sc=r["scores"]["baglam"]
            for name,verdict in (("deferred","ertele"),("boundary","sinir_farki"),("keep_matches","uyum")):
                require((pos in groups[name])==(sc["verdict"]==verdict),pos)
            require(sc["unique"]==(pos in groups["keep_unique"]),pos)
        else:
            require(not r["scores"] and not any(t["modes"].values()),pos)
    extra={pos:review["extra_review"][pos] for pos in plan["extra_controls"]}
    require(len(extra)==2 and set(extra).isdisjoint(old) and
            all(v["source"] in traces[k]["kept"] for k,v in extra.items()),"Ek kontroller")
    notes.update(phase="P454",baseline={k:plan[k] for k in groups},extra=extra)
    return data,notes


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P454.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),baseline={k:len(v) for k,v in notes['baseline'].items()},extra=len(notes['extra']),forms=dict(Counter(r["raw"] for r in rows)),controls=len(notes["controls"]),
             separate=dict(Counter(r["status"] for r in notes["controls"].values())),
             records=len(data),signatures=len({r["signature"] for r in rows+list(notes["controls"].values())}),
             main_signatures=len({r["signature"] for r in rows}),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P454",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P454",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P454",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
