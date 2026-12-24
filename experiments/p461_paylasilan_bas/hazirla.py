"""Yalnız hazırlık. Makbuzlar, girdi yapısı, hedef adresleri ve sözdizimi."""
from collections import Counter
from pathlib import Path
import ast
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if not __package__:
    sys.path.insert(0,str(ROOT))
from experiments.p460_gunluk_anlam.hazirla import (
    A1, P416, BASE, LEDGER, read, lines, digest, rel, require, subset)
from experiments.p461_paylasilan_bas.dosya import save

PREV=HERE.parent/"p460_gunluk_anlam"
RUN=PREV/"runs/20261220T125141041119Z"
PIN="149382e7aa15f9ab3725324c8880a19fc22c973f2d3b2604aa71bb40000268bf"
P317=HERE.parent/"p317_gunlukleri_archive"
SPLIT="P461 · K18.2 · beş TRAIN bağlantısı ve iki ayrı kontrol"
FILES=("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
       "kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
       "girdiler.json","hedefler.json")


def pinned():
    sources={}
    def pin(path,h):
        require(path.resolve().is_relative_to(ROOT) and digest(path)==h,rel(path))
        sources[rel(path)]=h
    note=PREV/"kosu_inceleme_makbuzu.json"
    pin(note,PIN)
    proof=read(note)
    pin(RUN/"receipt.json",proof["receipt_sha256"])
    pin(PREV/"preparation.json",proof["preparation_sha256"])
    prep,rc=read(PREV/"preparation.json"),read(RUN/"receipt.json")
    require(proof["phase"]==prep["phase"]==rc["phase"]=="P460" and proof["run"]==RUN.name
            and rc["preparation"]==proof["preparation_sha256"] and rc["checks"]==52
            and rc["a1_contract_id"]==prep["a1_contract_id"]==A1
            and rc["resume"]==prep["resume"] and rc["resume"]["trace_sha256"]==rc["outputs"]["izler.jsonl"]
            and not any(rc[n] for n in ("training_applied","calibration_applied","production_changed",
                                        "sealed_test_used","applied")),"P460")
    status=read(PREV/"status.json")
    require(status["state"]=="COMPLETE" and status["run"]=="runs/"+RUN.name and
            (PREV/"LATEST_COMPLETE.txt").read_text(encoding="utf8").strip()==RUN.name,"Koşu durumu")
    for folder,table in ((ROOT,prep["sources"]),(ROOT,prep["package"]),(RUN,rc["outputs"]),
                         (ROOT,proof["additional_sources"]),(PREV,proof["outputs"])):
        for name,h in table.items():
            pin(folder/name,h)
    lock=ROOT/"releases/p21-stable/lock.json"
    for f in (lock,BASE,LEDGER,PREV/"hazirla.py",PREV/"girdiler.json",PREV/"kosu_incelemesi.json",
              PREV/"dallar.tsv",RUN/"izler.jsonl",RUN/"kontroller.json",P317/"inceleme.json",
              P317/"receipt.json",P416/"kurallar.json",P416/"ortak.py",P416/"kontrol_yazim.json",
              P416/"kontrol_aday_eksigi.json",HERE.parent/"p458_belirtisiz_tamlama/bag.py"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    rule=next(r for r in read(P416/"kurallar.json")["rules"] if r["id"]=="K18")["branches"][1]
    require(not rule["match"] and set(rule["requires"])=={"esgudum_siniri","ortak_bas_kaniti"},"K18.2")
    return sources


def exclusions():
    old=read(RUN/"kontroller.json")["prior"]
    return set(old["other_controls"])|{v["position"] for v in old["separate"]}|{read(PREV/"hedefler.json")["genitive_control"]}


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    plan=review["next_proposal"]
    require(plan["phase"]=="P461" and plan["branches"]==["K18.2"] and plan["role_only"]
            and not plan["experiment_started"],"P460 önerisi")
    data=read(PREV/"girdiler.json")
    records={r["sid"]:r["units"] for r in lines(BASE)}
    units={u["address"]:u for seq in records.values() for u in seq}
    old={t["position"]:t for t in lines(RUN/"izler.jsonl")}
    require(len(old)==1220 and len(units)==1356 and len(records)==len(data)==84 and
            all(data[s]==" ".join(u["raw"]for u in seq) for s,seq in records.items()) and
            all(t["kept"]==units[k]["keys"] and not t["applied"]for k,t in old.items()),"Sözcük izleri")
    separate=plan["separate_predicates"]
    count=plan["counted_control"]
    sample=plan["connections"]
    ids={r["sid"] for r in sample}
    require(len(ids)==3 and len(sample)==5 and len(separate)==6 and len(count)==4 and
            Counter(r["raw"]for r in sample)==plan["patterns"] and sorted(plan["patterns"].values())==[1,2,2],
            "Bağlantı grupları")
    excluded=exclusions()
    reserved={q["position"] for t in ("yazim","aday_eksigi")for q in read(P416/("kontrol_"+t+".json"))["rows"]}
    require(len(excluded)==54 and len(reserved)==55 and excluded.isdisjoint(reserved),"Kontrol kümeleri")
    addresses=[*separate,*count,*(z for r in sample for z in r["positions"])]
    book={v["address"]:v for v in subset(LEDGER,{q["position"].split("/")[0]for q in addresses})}
    for q in addresses:
        k=q["position"]
        u,v=units[k],book[k]
        require(k not in excluded|reserved and v["role"]=="ranker_fit" and v["eligible"] and v["complete"]
                and u["complete"] and u["raw"]==v["raw"]==q["raw"] and q["signature"]==v["signature"]
                and q["source"]==v["gold_key"] and q["source"] in u["keys"] and q["candidates"]==len(u["keys"]),k)
    archive={r["position"]:r for r in read(P317/"inceleme.json")["rows"]}
    items={}
    for r in sample:
        k=r["conjunction"]
        ordered=[r[f] for f in ("left","conjunction","right","action")]
        a,b,c,e=[int(s.split("/")[1]) for s in ordered]
        span=records[r["sid"]][a:e+1]
        require(ordered==[q["position"]for q in r["positions"]] and a+1==b<c<e and
                all(s.split("/")[0]==r["sid"]for s in ordered) and units[k]["raw"]=="veya"
                and r["raw"]==" ".join(u["raw"]for u in span) and
                all(u["address"] not in excluded|reserved for u in span),k)
        if r["prior_317"]:
            before=archive[r["left"]]
            require(before["preferred_key"]==r["prior_317"] and r["prior_317"] in units[r["left"]]["keys"]
                    and before["original_key"]==r["positions"][0]["source"]!=r["prior_317"],k)
        items[k]=r
    require(len(items)==5 and sum(bool(r["prior_317"]) for r in sample)==2 and
            separate[2]["raw"]=="ve" and count[2]["raw"]=="günlük","Denetim grupları")
    require(len(plan["prior_focus"])==11 and len(plan["prior_comparison"])==8 and
            set(plan["prior_focus"]+plan["prior_comparison"])=={k for k,t in old.items()if t["assessment"]},
            "P460 koruma")
    surface=Counter(u["raw"].lower()for u in units.values()if u["raw"].lower() in ("ve","veya","yahut"))
    require(surface=={"veya":20,"ve":18},"Bağlaç envanteri")
    return data,dict(phase="P461",items=items,conjunctions=dict(surface),
                     **{k:v for k,v in plan.items()if k not in ("phase","connections","experiment_started")},
                     agent_draft=True,applied=False)


def build():
    sources=pinned()
    data,notes=inputs()
    marker=HERE/"LATEST_RUN.txt"
    for f,obj in (("girdiler.json",data),("hedefler.json",notes)):
        if marker.exists():
            require(read(HERE/f)==obj,"Başlamış koşunun verileri")
        else:
            save(HERE/f,obj)
    files=[HERE/f for f in FILES]+[ROOT/"DEVAM-NOKTASI-P461.md"]
    for f in files:
        if f.suffix==".py":
            compile(f.read_text(encoding="utf8"),rel(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    labels=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(len(labels)==len(set(labels)) and len(labels)>0,"Sınama adları")
    inv=dict(records=len(data),traces=1220,connections=len(notes["items"]),patterns=len(notes["patterns"]),
             target_records=notes["sentence_ids"],conjunctions=notes["conjunctions"],prior_317=2,controls=2,
             prior_focus=11,prior_comparison=8,checks=len(labels),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    manifest=dict(phase="P461",split=SPLIT,source_run=RUN.name,a1_contract_id=A1,inventory=inv,
                  sources=sources,package={rel(f):digest(f)for f in files},agent_draft=True,model_training=False,
                  production_changed=False,training_applied=False,calibration_applied=False,sealed_test_used=False,applied=False)
    tag=HERE/"preparation.json"
    if marker.exists():
        require(read(tag)==manifest,"Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json",dict(phase="P461",state="READY",experiment_started=False,
             preparation=digest(tag),run=None,message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P461",inv,len(sources),"kaynak",len(files),"paket dosyası")


if __name__=="__main__":
    build()
