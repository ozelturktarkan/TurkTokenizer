"""P455 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p454_arac_baglami.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p454_arac_baglami"
RUN=PREV/"runs/20261218T214534258307Z"
PIN="870b8bbdea3566da5443bf4d55ae98a77a3806a0ad010173c8f1c12d0085a30c"
SPLIT="P455 · 12 TRAIN konumu, 10 cümle · K04.1 ve K04.3"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P454" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==40
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P454 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P454 durumu")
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


# Sadece ölçümde kullanılacak ajan taslağı. Hedef ve yönetici adresleri P435'teki sözcük sırasıdır.
# Hedef, hedefin görevi, sol komşu, sağdaki yönetici, sağdaki tamlanan.
LINKS={
    "2.1.379/5":("kapsam",4,None,6),
    "2.1.2459/10":("nesne",9,11,None),
    "2.1.2466/7":("iyelik",6,8,None),
    "2.1.5543/5":("nesne",4,6,None),
    "2.1.5619/9":("iyelik",8,10,None),
    "2.1.5620/16":("iyelik",15,17,None),
    "2.1.5623/5":("iyelik",4,6,None),
    "2.1.5623/10":("nesne",9,11,None),
    "2.1.5644/4":("iyelik",3,13,None),
    "2.1.5662/6":("ilgi",5,None,9),
    "2.1.5662/20":("iyelik",19,21,None),
    "2.1.5684/21":("nesne",20,22,None),
}


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P455" and plan["branches"]==["K04.1","K04.3"],"P454 önerisi")
    data=read(PREV/"girdiler.json")
    prior=read(PREV/"hedefler.json")
    records=list(lines(BASE))
    old={t["position"]:t for t in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in records for u in r["units"]}
    require(len(records)==len(data)==84 and len(old)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records) and
            all(t["kept"]==units[k]["keys"] and not t["applied"] for k,t in old.items()),"P453 ve P454")
    require(set(LINKS)=={q["position"] for q in plan["positions"]} and len(plan["positions"])==12
            and len({p.split("/")[0] for p in LINKS})==10,"12 adres")
    reserved={r["position"] for g in ("yazim","aday_eksigi") for r in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(reserved)==55 and not set(LINKS).intersection(reserved|set(prior["items"])|set(prior["controls"])),
            "Kontrol adresleri")
    book={r["address"]:r for r in subset(LEDGER,{k.split("/")[0] for k in LINKS})}
    def target(sid,slot):
        if slot is None:
            return None
        pos=f"{sid}/{slot}"
        r=book[pos]
        u=units[pos]
        require(r["raw"]==u["raw"] and r["role"]=="ranker_fit" and r["eligible"] and r["complete"]
                and u["complete"] and r["gold_key"] in u["keys"] and pos not in reserved,pos)
        return dict(position=pos,raw=u["raw"],key=r["gold_key"])
    items={}
    for q in plan["positions"]:
        pos=q["position"]
        sid,index=pos.split("/")
        group,left,right,head=LINKS[pos]
        v=target(sid,int(index))
        require(sid==q["sid"] and v["raw"]==q["raw"] and units[pos]["start"]==q["start"] and
                len(old[pos]["kept"])==book[pos]["candidates"]==q["candidates"]==8,pos)
        items[pos]=dict(**q,source=v["key"],group=group,left=target(sid,left),action=target(sid,right),
                        head=target(sid,head),signature=book[pos]["signature"])
    require(Counter(r["raw"] for r in items.values())=={"verilerini":6,"verileri":5,"verilerinin":1} and
            items[plan["genitive_control"]]["group"]=="ilgi" and items[plan["scope_review"]]["group"]=="kapsam",
            "Yazımlar")
    cue=review["evidence"][plan["supported_target"]]
    require(cue["address"]==plan["cue_mismatch"] and not cue["source_match"] and
            cue["source"]==items[cue["address"]]["source"] and
            cue["recorded"]==old[plan["supported_target"]]["proof"]["virgul"]["key"],"P454 dayanağı")
    watch={k:plan[k] for k in ("keep_matches","keep_unique","keep_deferred","extra_controls")}
    require([len(v) for v in watch.values()]==[36,27,1,2] and len(prior["controls"])==49
            and set(watch["keep_matches"]+watch["keep_deferred"])==set(prior["items"]),"P454 koruma")
    return data,dict(phase="P455",items=items,controls=prior["controls"],baseline=watch,
                     cue=dict(**cue,target=plan["supported_target"]),agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    started=(HERE/"LATEST_RUN.txt").exists()
    for name,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if started:
            require(read(HERE/name)==obj,"Koşu verisi değişti")
        else:
            write(HERE/name,obj)
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P455.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),baseline={k:len(v) for k,v in notes['baseline'].items()},groups=dict(Counter(r['group'] for r in rows)),forms=dict(Counter(r["raw"] for r in rows)),controls=len(notes["controls"]),
             separate=dict(Counter(r["status"] for r in notes["controls"].values())),
             records=len(data),target_records=len({r['sid'] for r in rows}),
             main_signatures=len({r["signature"] for r in rows}),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P455",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P455",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P455",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
