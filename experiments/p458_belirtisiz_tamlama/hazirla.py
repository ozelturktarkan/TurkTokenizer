"""P458 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p457_ad_sahip_sayisi.hazirla import (
    RUN as PREVIOUS_RUN, A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p457_ad_sahip_sayisi"
RUN=PREV/"runs/20261220T105547393363Z"
PIN="7a490c90b37b7cac9f54c37d686d21ce3d0239caaaddb14d07ede1b04702335d"
SPLIT="P458 · 15 TRAIN konumu ve 2 ayrı kontrol · K03.3"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P457" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==43
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P457 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P457 durumu")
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


# Ajanın yalnız ölçümde kullanılan öbek sınırı taslağı.
# İlk konumda daha geniş bir ad öbeği, ikincide ilgi ekiyle dış başa bağlanan bir iç baş var.
OUTER={"2.1.379/5":("ust_bas","2.1.379/6"),
       "2.1.5662/6":("ic_ve_dis","2.1.5662/9")}


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P458" and plan["branches"]==["K03.3"],"P457 önerisi")
    data=read(PREV/"girdiler.json")
    records=list(lines(BASE))
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in records for u in r["units"]}
    require(len(records)==len(data)==84 and len(old)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records) and
            all(t["kept"]==units[k]["keys"] and not t["applied"] for k,t in old.items()),"P453 ve P457")
    main={q["position"] for q in plan["positions"]}
    sep={q["position"] for q in plan["control_positions"]}
    negative=plan["secondary_genitive"]
    inv=review["position_inventory"]
    require(len(main)==len(plan["positions"])==15 and sep==set(OUTER)==set(plan["separate"]) and
            main.isdisjoint(sep) and main|sep==set(inv) and negative not in inv and
            set(read(PREVIOUS_RUN/"kontroller.json")["separate"])==sep,"15 ana ve iki ayrı konum")
    reserved={r["position"] for g in ("yazim","aday_eksigi") for r in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(reserved)==55 and (main|sep).isdisjoint(reserved),"P416 kontrolü")
    book={r["address"]:r for r in subset(LEDGER,{k.split("/")[0] for k in set(inv)|{negative}})}
    def source(pos):
        u=units[pos]
        r=book[pos]
        require(pos not in reserved and r["role"]=="ranker_fit" and r["eligible"] and r["complete"]
                and u["complete"] and r["raw"]==u["raw"] and r["gold_key"] in u["keys"],pos)
        return r["gold_key"]
    def target(q):
        k=q["position"]
        u=units[k]
        ref=inv[k]
        left=q["left"]
        require(k==f'{q["sid"]}/{int(left.split("/")[1])+1}' and left.split("/")[0]==q["sid"] and
                q["start"]==u["start"] and q["raw"]==u["raw"] and q["left_raw"]==units[left]["raw"] and
                len(u["keys"])==q["candidates"] and source(k)==ref["source"] and source(left)==ref["left_source"]
                and ref["signature"]==book[k]["signature"] and ref["left"]==left,k)
        scope,outer=OUTER.get(k,("ana",None))
        return dict(**q,source=ref["source"],left_source=ref["left_source"],signature=ref["signature"],
                    group=q["left_raw"].lower()+" + "+json.loads(ref["source"])[0],
                    scope=scope,outer=outer,outer_source=source(outer) if outer else None)
    items={q["position"]:target(q) for q in plan["positions"]}
    separate={q["position"]:target(q) for q in plan["control_positions"]}
    require(Counter(q["group"] for q in items.values())=={"günlük + dosya":10,"performans + veri":3,
            "günlük + veri":1,"geçmiş + veri":1} and len({q["sid"] for q in items.values()})==9
            and len({q["signature"] for q in inv.values()})==10,"Dağılım")
    previous=read(PREV/"hedefler.json")
    g=previous["genitive_control"]
    require(negative==g["position"] and g["source"]==source(negative) and g["left_source"]==source(g["left"])
            and set(plan["keep_multiple"])==set(previous["items"])<=main and
            set(plan["witness_uses"])<=main and plan["witness"] in sep and
            all(len(old[k]["modes"]["ortak"])==3 for k in plan["keep_multiple"]),"Sayı ve ilgi kayıtları")
    return data,dict(phase="P458",items=items,separate=separate,genitive_guard=g,
                     prior_multiple=plan["keep_multiple"],witness=plan["witness"],uses=plan["witness_uses"],
                     previous=plan["previous"],agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P458.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),separate=len(notes["separate"]),records=len(data),
             groups=dict(Counter(q["group"] for q in rows)),target_records=len({r["sid"] for r in rows}),
             combined_records=len({r["sid"] for r in rows+list(notes["separate"].values())}),
             prior_multiple=len(notes["prior_multiple"]),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P458",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P458",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P458",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
