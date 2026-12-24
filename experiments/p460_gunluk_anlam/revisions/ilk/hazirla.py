"""P460 · Yalnız makbuz, arşiv, sözdizimi ve girdi yapısını denetle."""
from collections import Counter
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if __name__=="__main__" and not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p459_sifat_tamlama.hazirla import (
    RUN as PREVIOUS_RUN, A1, LEDGER, CACHE, DELTA, CONTROLS, P416, read, digest, write, require, rel, lines, subset)

PREV=HERE.parent/"p459_sifat_tamlama"
RUN=PREV/"runs/20261220T114001970992Z"
PIN="13d8e84535e817be2de25cf088aedb764c0ef34250825236c7b25fd64bf6bc4c"
SPLIT="P460 · 11 ana ve 8 karşılaştırma · TRAIN"
BASE=HERE.parent/"p453_arac_adi/runs/20261218T213114182817Z/izler.jsonl"
FILES=("__init__.py","BASLAT.cmd","run.py","hazirla.py","anlam.py","izler.py","kontrol.py",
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
    require(proof["phase"]==rc["phase"]==prep["phase"]=="P459" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==45
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and not any(rc[k] for k in ("applied","training_applied","calibration_applied",
                                        "production_changed","sealed_test_used")),"P459 makbuzu")
    state=read(PREV/"status.json")
    require(state["state"]=="COMPLETE" and state["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"P459 durumu")
    for directory,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),
                            (ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(directory/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (lock,LEDGER,CACHE,DELTA,CONTROLS,P416/"ortak.py",P416/"kurallar.json",
              ROOT/"typed_candidates_p21.py",ROOT/"context_p21.py",PREV/"bag.py", PREV/"hazirla.py",PREV/"dallar.tsv",RUN/"kontroller.json",RUN/"karsilastirma.json",HERE.parent/"p443_sen_se_uzak_bas/izler.py",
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
    require(plan["phase"]=="P460" and plan["branches"]==["K01.1","K03.3"] and
            review["run"]==RUN.name and not review["rerun"] and not plan["experiment_started"],"P459 önerisi")
    data=read(PREV/"girdiler.json")
    records=list(lines(BASE))
    old={v["position"]:v for v in lines(RUN/"izler.jsonl")}
    units={u["address"]:u for r in records for u in r["units"]}
    require(len(records)==len(data)==84 and len(old)==1220 and len(units)==1356 and
            all(data[r["sid"]]==" ".join(u["raw"] for u in r["units"]) for r in records) and
            all(t["kept"]==units[k]["keys"] and not t["applied"] for k,t in old.items()),"P453 ve P459")
    focus,other=set(plan["focus"]),set(plan["comparison"])
    target=focus|other
    items=read(PREV/"hedefler.json")["items"]
    require(len(focus)==11 and len(other)==8 and len(target)==len(items)==len(plan["positions"])==19
            and target==set(items)==set(review["position_inventory"])=={k for k,v in old.items() if v["active"]}
            and {q["position"] for q in plan["positions"]}==target,"11 + 8")
    controls=read(RUN/"kontroller.json")
    reserved={r["position"] for name in ("yazim","aday_eksigi") for r in read(P416/("kontrol_"+name+".json"))["rows"]}
    blocked=reserved|set(controls["other_controls"])|set(plan["separate"])|{plan["genitive_control"]}
    require(len(reserved)==55 and len(blocked)==109 and len(controls["other_controls"])==51 and
            {q["position"] for q in controls["separate"]}==set(plan["separate"]),"Kontroller")
    context=review["context_review"]
    addresses=target|{r["left"] for r in items.values()}|set(context)
    require(addresses.isdisjoint(blocked),"Ayrı adresler")
    book={v["address"]:v for v in subset(LEDGER,{k.split("/")[0] for k in addresses})}
    for k in addresses:
        v=book[k]
        require(v["role"]=="ranker_fit" and v["eligible"] and v["complete"] and units[k]["complete"]
                and v["raw"]==units[k]["raw"] and v["gold_key"] in units[k]["keys"],k)
    for k,q in context.items():
        require(book[k]["gold_key"]==q["source"] and q["raw"]==units[k]["raw"],k)
    selected={}
    for r in plan["positions"]:
        k,l=r["position"],r["left"]
        q=items[k]
        require(all(q[f]==v for f,v in r.items()) and q["source"]==book[k]["gold_key"]
                and q["left_source"]==book[l]["gold_key"] and q["signature"]==book[k]["signature"]
                and old[k]["left"]==l and l.split("/")[0]==k.split("/")[0]==q["sid"]
                and int(l.split("/")[1])+1==int(k.split("/")[1])
                and q["start"]==units[k]["start"] and q["left_start"]==units[l]["start"],k)
        selected[k]={**q,"prior_group":q["group"],"group":"ana" if k in focus else "karsilastirma"}
    require(Counter((selected[k]["left_raw"].lower(),json.loads(selected[k]["source"])[0])
                    for k in focus)=={("günlük","dosya"):10,("günlük","veri"):1} and
            len({selected[k]["sid"] for k in focus})==7 and len({q["signature"] for q in selected.values()})==14,
            "Ana konumlar")
    for name,expected,num in (("keep_common",review["accepted"]["ortak"],6),("keep_pairs",review["matches"]["ortak"],4),
                               ("wide_added",review["gained_wide"],9),("open_wide",review["deferred_by_mode"]["genis"],4)):
        require(set(plan[name])==set(expected) and len(expected)==num,name)
    require(len(plan["keep_matches"])==3 and len(plan["prior_extras"])==22 and len(plan["prior_multiple"])==6
            and len(plan["non_adj_rivals"])==6 and len(plan["boundary_review"])==2,"Koruma")
    groups=plan["evidence_groups"]
    require(len(groups["frequency"])==1 and len(groups["nominal_parallel"])==4 and
            {k.split("/")[0] for k in groups["nominal_parallel"]}==set(plan["related_texts"][0])
            and all(k in old and k not in blocked for group in groups.values() for k in group),"Dayanaklar")
    return data,dict(phase="P460",items=selected,context=context,
                     **{k:v for k,v in plan.items() if k not in ("positions","phase","experiment_started")},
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
    files=[HERE/name for name in FILES]+[ROOT/"DEVAM-NOKTASI-P460.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf-8-sig"),rel(f),"exec")
    rows=list(notes["items"].values())
    inv=dict(positions=len(rows),focus_sentences=7,records=len(data),groups=dict(Counter(r["group"] for r in rows)),
             target_records=len({r["sid"] for r in rows}),signatures=len({r["signature"] for r in rows}),
             separate=len(notes["separate"]),former_pairs=len(notes["keep_matches"]),
             non_adj_rivals=len(notes["non_adj_rivals"]),prior_extra=len(notes["prior_extras"]),
             cache=read(PREV/"preparation.json")["inventory"]["cache"])
    obj=dict(phase="P460",a1_contract_id=A1,split=SPLIT,source_run=RUN.name,inventory=inv,
             package={rel(f):digest(f) for f in files},sources=sources,agent_draft=True,
             model_training=False,training_applied=False,calibration_applied=False,
             production_changed=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if started:
        require(read(tag)==obj,"Başlamış koşunun girdileri değiştirilemez")
    else:
        write(tag,obj)
        write(HERE/"status.json",dict(phase="P460",state="READY",experiment_started=False,
              run=None,preparation=digest(tag),message="Paket hazır. BASLAT.cmd ile kullanıcı başlatacak."))
    print("P460",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
