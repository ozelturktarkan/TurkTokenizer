"""P452 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p451_eylem_adi_emir.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p451_eylem_adi_emir"
RUN=PREV/"runs/20261218T205334757193Z"
PIN="eef7e54f13284b59e1de54c047e489086ce99761d516571d4c752a8a2a5b7fd5"
SPLIT="P451 · 10 TRAIN konumu, iki emir kontrolü · geliştirme"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P451" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==36
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P451 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P451 durumu")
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
    return sources


def inputs():
    plan=read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P452" and plan["branches"]==["K19.2","K19.3"],"P451 önerisi")
    sentences=read(PREV/"girdiler.json")
    ref=read(PREV/"hedefler.json")["items"]
    data={}
    for row in lines(RUN/"izler.jsonl"):
        c=row["code"]
        if c not in ref:
            continue
        s=sentences[c]
        units={u["index"]:u for u in row["units"]}
        for tr in row["traces"]:
            u=units[tr["index"]]
            addr=f'{s["doc"]}.{s["order"]}/{u["index"]}'
            joint=tr["modes"]["joint"]
            require(addr not in data and u["start"]==tr["start"] and
                    s["text"][u["start"]:u["end"]]==u["raw"] and not joint["applied"],addr)
            data[addr]=dict(code=c,raw=u["raw"],start=u["start"],doc=s["doc"],keys=u["keys"],
                            complete=u["complete"],origin=u["origin"],role=joint["role"],
                            links=joint["links"],supported=joint["supported"],kept=joint["kept"])
    require(len(data)==53 and len({v["code"] for v in data.values()})==33,"P451 izleri")
    target=plan["paths"]
    cmd=plan["command_controls"]
    require(len(target)==len(plan["positions"])==10 and len(cmd)==2 and
            set(target).isdisjoint(cmd) and set(cmd)<=set(data),"Hedefler")
    ledger={r["address"]:r for r in subset(LEDGER,{pos.split("/")[0] for pos in target})}
    items={}
    for q in plan["positions"]:
        pos=q["position"]
        u=data[pos]
        row=ledger[pos]
        require(pos not in items and all(u[k]==q[k] for k in ("code","raw","start")) and
                u["complete"] and u["links"] and u["supported"]==target[pos] and
                set(target[pos])<=set(u["kept"])<=set(u["keys"]) and row["raw"]==u["raw"] and
                row["document"]==u["doc"] and row["role"]=="ranker_fit" and row["eligible"]
                and row["complete"] and row["signature"],pos)
        old=ref[u["code"]]
        agent=old["position"]==pos
        if agent:
            require(old["original"]==row["gold_key"] and old["preferred"] in target[pos]
                    and old["alternate"] in target[pos],pos)
        gap=row["gold_key"] not in u["keys"]
        require(gap==(row["status"]=="root_gap")==(pos==plan["root_gap"]),pos)
        items[pos]=dict(**q,paths=target[pos],role=u["role"],source=row["gold_key"],
                        preferred=old["preferred"] if agent else row["gold_key"],
                        group="taslak" if agent else "eksik" if gap else "kaynak",
                        alternate=old["alternate"] if agent else None,gap=gap)
    require(Counter(q["group"] for q in items.values())=={"taslak":6,"kaynak":3,"eksik":1}
            and len(set(items))==10 and len({q["code"] for q in items.values()})==9,"Gruplar")
    return data,dict(phase="P452",items=items,controls={pos:data[pos] for pos in cmd},
                     agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P452.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),forms=dict(Counter(r["raw"] for r in rows)),controls=len(notes["controls"]),
             groups=dict(Counter(r["group"] for r in rows)),roles=dict(Counter(r["role"] for r in rows)),
             records=len({r["code"] for r in rows}),traces=len(data),
             cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P452",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P452",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P452",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
