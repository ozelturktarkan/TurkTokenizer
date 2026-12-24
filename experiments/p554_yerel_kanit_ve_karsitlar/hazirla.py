"""P554 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p553_kosul_kaniti_ve_tur import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
INPUT=old.PREV
NATURAL="2.1.1243/1"
RUN=PREV/"runs/20261223T163508573731Z"
PIN="50f28a4f40dbafbd44dd1623a1bfd3d50de299ac6138624086cfa3396fd16561"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
P549,INDEX=old.P549,old.INDEX
BASE=ROOT/"experiments/p547_uc_desen_train/runs/20261223T044354851979Z/train_karsilastirma.tsv"
FLAGS=dict(old.FLAGS)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","takdirde_21.tsv","aday_izleri.tsv","tur_18.tsv",
         "kanit_21.tsv","hedef_2.tsv","eksilti_1.tsv","koruma_15.tsv","karsit_9.tsv","sifat_fiil_110.tsv","ayri_4.tsv","kontrol_146.tsv","panel_515.tsv","BAGLANTILAR.md","sonuclar.json","SONUC.md")


def sources():
    pins={}
    def pin(f,want):
        k=rel(f)
        require(f.resolve().is_relative_to(ROOT) and pins.get(k,want)==want and
                (k in pins or digest(f)==want),k)
        pins[k]=want
    f=PREV/"kosu_inceleme_makbuzu.json"
    pin(f,PIN)
    note=read(f)
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P553 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==75 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P553 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                BASE,PREV/"inceleme_3.tsv",INPUT/"girdiler.json",INPUT/"referans.json",INDEX,P549/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    ctrl=table(RUN/"kontrol_146.tsv")
    panel=table(RUN/"panel_515.tsv")
    refs=read(INPUT/"referans.json")["targets"]
    known=read(INPUT/"girdiler.json")
    previous=table(RUN/"tur_18.tsv")
    opened={w["address"]for w in table(PREV/"inceleme_3.tsv")}
    cases={v["address"]:v for v in table(RUN/"takdirde_21.tsv")}
    protected={w["address"] for w in previous if w["retry"]==w["gold"]}
    main={k for k in opened if cases[k]["outer_ref"]}
    require(digest(PREV/"kosu_inceleme_makbuzu.json")==PIN and len(cases)==len(refs)==21 and
        len(previous)==len(known)==18 and len(protected)==15 and set(known)-protected==opened and
        len(opened)==3 and {cases[k]["phrase"] for k in main}=={"geldiği takdirde","değiştirmediği takdirde"}
        and len(main)==2 and all(w["first_hit"]=="True" for w in previous),"P553 iki hedef ve eksilti")
    require(len(ctrl)==146 and sum(v["selected"]==v["gold"] for v in ctrl)==142 and
        len(panel)==515 and sum(v["after"]=="True" for v in panel)==489 and
        all(w["same"]=="True" and w["cold"]==w["proposal"] and w["ids_after"]==w["cold_ids"]
            for w in panel),"P553 kontrolleri")
    require(NATURAL not in cases and NATURAL not in {v["address"] for v in ctrl},"Ayrı doğal karşıt")
    return dict(phase="P554",source_run=RUN.name,components=read(RUN/"sonuclar.json")["components"],
        main=21,targets=2,ellipsis=1,protected_retry=15,added=18,overlap=3,controls=146,
        distinct=164,protect=142,separate=4,panel=515,protected=489,contrast=9,
        natural=1,designed=4,masked=4,protected_adj=110,review="agent_draft",development_only=True,
        reference_stage="after_trace",roles=dict(Counter(w["role"]for w in previous)),
        groups=dict(Counter(w["group"]for w in refs)),scope_review=sum(v["scope_review"]for v in refs),**FLAGS)


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    pins=sources()
    save(HERE/"plan.json",plan())
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    names=[n.args[0].value for n in ast.walk(tree)if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(names)==len(set(names)),"Sınama adları")
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P554.md")
    save(HERE/"preparation.json",dict(phase="P554",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P554",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P554 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),"P554")


if __name__=="__main__":
    build()
