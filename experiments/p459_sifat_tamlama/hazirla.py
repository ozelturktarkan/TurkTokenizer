"""P459 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p458_belirtisiz_tamlama.hazirla import (
    RUN as PREVIOUS_RUN, A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p458_belirtisiz_tamlama"
RUN=PREV/"runs/20261220T111240358710Z"
PIN="e62efe92ac3d5b4e4a4d1ffc799365bc0541965d28021d8f6376fb1cd885ed74"
SPLIT="P459 · 19 TRAIN konumu · K01.1 ve K03.3"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P458" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==46
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P458 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P458 durumu")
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
    for path in (BASE,PREVIOUS_RUN/"kontroller.json",PREV/"girdiler.json",PREV/"hedefler.json",PREV/"kosu_incelemesi.json",
                 RUN/"result.json",RUN/"izler.jsonl",P416/"kontrol_yazim.json",P416/"kontrol_aday_eksigi.json"):
        require(rel(path) in sources,rel(path))
    return sources


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P459" and plan["branches"]==["K01.1","K03.3"],"P458 önerisi")
    data=read(PREV/"girdiler.json")
    records=list(lines(BASE))
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in records for u in r["units"]}
    require(len(records)==len(data)==84 and len(old)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records) and
            all(t["kept"]==units[k]["keys"] and not t["applied"] for k,t in old.items()),"P453 ve P458 kayıtları")
    rivals={k for k,t in old.items() if t["reason"]=="sol_tur_rakibi"}
    selected={k for k in rivals if old[k]["left"]["adj"] and old[k]["left"]["noun"]}
    core,extra=set(plan["prior_deferred"]),set(plan["extension"])
    require(len(rivals)==25 and len(selected)==len(plan["positions"])==19 and
            selected==set(review["position_inventory"])=={q["position"] for q in plan["positions"]}
            and rivals-selected==set(plan["non_adj_rivals"]) and core|extra==selected
            and len(core)==12 and len(extra)==7,"12 + 7 konum")
    reserved={q["position"] for g in ("yazim","aday_eksigi") for q in read(P416/("kontrol_"+g+".json"))["rows"]}
    side=read(RUN/"kontroller.json")
    controls=set(plan["separate"])|set(side["remaining"])|{plan["genitive_control"]}
    require(len(reserved)==55 and len(controls)==54 and selected.isdisjoint(controls|reserved)
            and {q["position"] for q in side["separate"]}==set(plan["separate"]),"Kontrol grupları")
    book={v["address"]:v for v in subset(LEDGER,{k.split("/")[0] for k in selected})}
    def source(k):
        u,v=units[k],book[k]
        require(k not in reserved and v["role"]=="ranker_fit" and v["eligible"] and v["complete"]
                and u["complete"] and u["raw"]==v["raw"] and v["gold_key"] in u["keys"],k)
        return v["gold_key"]
    items={}
    for q in plan["positions"]:
        k,l=q["position"],q["left"]
        r=review["position_inventory"][k]
        require(q["sid"]==k.split("/")[0]==l.split("/")[0] and int(k.split("/")[1])==int(l.split("/")[1])+1
                and l==old[k]["left"]["position"] and source(l)==r["left_source"] and source(k)==r["source"]
                and q["raw"]==units[k]["raw"] and q["left_raw"]==units[l]["raw"]
                and q["left_start"]==units[l]["start"] and q["start"]==units[k]["start"]
                and q["candidates"]==len(units[k]["keys"]) and q["left_candidates"]==len(units[l]["keys"])
                and r["signature"]==book[k]["signature"] and not old[k]["modes"]["ortak"],k)
        ref=r.get("prior_349")
        require(not ref or ref in old[k]["head"],"Önceki inceleme yolu")
        items[k]=dict(**q,source=r["source"],left_source=r["left_source"],signature=r["signature"],
                      prior_349=ref,group="erteleme" if k in core else "ek")
    require(len({q["sid"] for q in items.values()})==len({q["signature"] for q in items.values()})==14
            and Counter(json.loads(q["left_source"])[3] for q in items.values())=={"ADJ":15,"NOUN":4}
            and {k for k,q in items.items() if q["source"] not in old[k]["head"]}==set(plan["right_source_differences"]),
            "Kayıtlı kaynaklar")
    keep={name:plan[name] for name in ("keep_matches","separate","genitive_control","non_adj_rivals",
          "prior_multiple","prior_extras","boundary_review","repetition","right_source_differences")}
    require([len(keep[n]) for n in ("keep_matches","separate","non_adj_rivals","prior_multiple","prior_extras",
            "boundary_review","repetition","right_source_differences")]==[3,2,6,6,22,2,9,2],"Koruma")
    return data,dict(phase="P459",items=items,**keep,agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P459.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),records=len(data),groups=dict(Counter(r["group"] for r in rows)),
             target_records=len({r["sid"] for r in rows}),signatures=len({r["signature"] for r in rows}),
             separate=len(notes["separate"]),former_pairs=len(notes["keep_matches"]),
             non_adj_rivals=len(notes["non_adj_rivals"]),prior_extra=len(notes["prior_extras"]),
             cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P459",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P459",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P459",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
