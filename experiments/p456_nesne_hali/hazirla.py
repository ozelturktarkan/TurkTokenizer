"""P456 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p455_iyelik_belirtme.hazirla import (
    A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p455_iyelik_belirtme"
RUN=PREV/"runs/20261218T215938675069Z"
PIN="d1769aadfa11e0bfd2790f0f674ceb2b707e96e1c0a56c8383316d2ec292c673"
SPLIT="P456 · 17 TRAIN konumu, 15 cümle · K04.1, K04.2 ve K04.3"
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P455" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==42
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P455 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P455 durumu")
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


# Ajanın karşılaştırma taslağı. Sütunlar dış yapı, eylem, sol dayanak, eylem adının başı.
# Yalnız ölçümde kullanılır. Kaynak etiketleri ve eski öneriler birbirinden ayrıdır.
LINKS={
    "2.1.2596/13": ("iyelik_belirtme",14,12,None),
    "2.1.2842/3":  ("belirtme",4,2,None),
    "2.1.2842/8":  ("belirtme",9,None,10),
    "2.1.393/6":   ("iyelik_belirtme",7,None,None),
    "2.1.5514/7":  ("belirtme",8,None,None),
    "2.1.5514/10": ("belirtme",11,9,None),
    "2.1.5522/11": ("iyelik_belirtme",12,10,None),
    "2.1.5523/19": ("yalin_iyelik",20,18,None),
    "2.1.5531/8":  ("belirtme",9,None,None),
    "2.1.5537/8":  ("belirtme",9,None,None),
    "2.1.5605/13": ("iyelik_belirtme",14,12,None),
    "2.1.5619/5":  ("iyelik_belirtme",6,4,None),
    "2.1.5620/8":  ("iyelik_belirtme",9,7,None),
    "2.1.5662/9":  ("iyelik_belirtme",10,6,None),
    "2.1.5663/18": ("iyelik_belirtme",19,15,None),
    "2.1.6060/9":  ("belirtme",10,None,11),
    "2.1.904/14":  ("iyelik_belirtme",15,13,None),
}


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P456" and set(plan["branches"])=={"K04.1","K04.2","K04.3"},"P455 önerisi")
    data=read(PREV/"girdiler.json")
    prior=read(PREV/"hedefler.json")
    records=list(lines(BASE))
    old={t["position"]:t for t in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in records for u in r["units"]}
    require(len(records)==len(data)==84 and len(old)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records) and
            all(t["kept"]==units[k]["keys"] and not t["applied"] for k,t in old.items()),"P453 ve P455")
    sids={k.split("/")[0] for k in LINKS}
    selected={k for k,t in old.items() if k not in prior["items"] and t["modes"]["obek"]}
    require(selected==set(LINKS)=={q["position"] for q in plan["positions"]}==set(review["unscored_review"])
            and len(plan["positions"])==17 and len(sids)==15,"Önceden belirlenmiş 17 konum")
    reserved={r["position"] for g in ("yazim","aday_eksigi") for r in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(reserved)==55 and selected.isdisjoint(reserved|set(prior["items"])|set(prior["controls"])|
            set(plan["p454_keep_matches"]+plan["p454_keep_deferred"]+plan["extra_controls"])),"Ayrı kontroller")
    book={r["address"]:r for r in subset(LEDGER,sids)}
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
        group,right,left,head=LINKS[pos]
        v=target(sid,int(index))
        ref=review["unscored_review"][pos]
        past=old[pos]["modes"]["ortak"]
        action=target(sid,right)
        require(sid==q["sid"] and v["raw"]==q["raw"] and units[pos]["start"]==q["start"] and
                len(old[pos]["kept"])==book[pos]["candidates"]==q["candidates"] and
                ref["signature"]==book[pos]["signature"] and ref["proposed"]==past and
                v["key"]==ref["source"] and action["key"]==ref["action_source"] and
                (pos in plan["previous_proposals"])==bool(past) and
                (pos in plan["deferred"])==bool(not past),pos)
        earlier=ref.get("earlier_preference")
        require(earlier is None or earlier in old[pos]["kept"],pos)
        items[pos]=dict(**q,source=v["key"],group=group,left=target(sid,left),action=action,
                        head=target(sid,head),signature=ref["signature"],earlier=earlier,
                        earlier_review=ref.get("earlier_review"),subset="oneri" if past else "erteleme")
    require(Counter(r["subset"] for r in items.values())=={"oneri":13,"erteleme":4} and
            Counter(r["group"] for r in items.values())=={"iyelik_belirtme":9,"belirtme":7,"yalin_iyelik":1} and
            len({r["signature"] for r in items.values()})==14 and
            len({(r["signature"],r["start"]) for r in items.values()})==16,"Hedef dökümü")
    watch={k:plan[k] for k in ("keep_matches","keep_unique","separate","left_review","p454_keep_matches",
                               "p454_keep_unique","p454_keep_deferred","extra_controls")}
    require([len(v) for v in watch.values()]==[10,5,2,2,36,27,1,2] and len(prior["controls"])==49
            and set(watch["keep_matches"]+watch["separate"])==set(prior["items"]),"Önceki kontroller")
    return data,dict(phase="P456",items=items,controls=prior["controls"],baseline=watch,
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
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P456.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),baseline={k:len(v) for k,v in notes['baseline'].items()},groups=dict(Counter(r['group'] for r in rows)),forms=dict(Counter(r["raw"] for r in rows)),controls=len(notes["controls"]),
             separate=dict(Counter(r["status"] for r in notes["controls"].values())),
             records=len(data),target_records=len({r['sid'] for r in rows}),
             main_signatures=len({r["signature"] for r in rows}),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P456",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P456",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P456",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
