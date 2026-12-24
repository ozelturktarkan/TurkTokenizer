"""P553 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p552_takdirde_bag_ve_tur import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
RUN=PREV/"runs/20261223T162209620288Z"
PIN="d3f1ce638cd05479478e1c3b1af0c05aed66d8506a2374d62516bf2a66ab2675"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
P549,INDEX=old.P549,old.INDEX
BASE=ROOT/"experiments/p547_uc_desen_train/runs/20261223T044354851979Z/train_karsilastirma.tsv"
FLAGS=dict(old.FLAGS)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","takdirde_21.tsv","aday_izleri.tsv","tur_18.tsv",
         "kanit_21.tsv","eksik_3.tsv","virgulsuz_13.tsv","ayri_4.tsv","kontrol_146.tsv","panel_515.tsv","BAGLANTILAR.md","sonuclar.json","SONUC.md")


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
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P552 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==117 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P552 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                BASE,PREV/"inceleme_21.tsv",PREV/"girdiler.json",PREV/"referans.json",INDEX,P549/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    ctrl={v["address"]:v for v in table(RUN/"kontrol_146.tsv")}
    panel=table(RUN/"panel_515.tsv")
    inputs=read(PREV/"girdiler.json")
    refs=read(PREV/"referans.json")["targets"]
    review={w["address"]:w for w in table(PREV/"inceleme_21.tsv")}
    rows={w["address"]:w for w in table(RUN/"takdirde_21.tsv")}
    types={w["address"]:w for w in table(RUN/"tur_18.tsv")}
    prior=rows.keys()&ctrl.keys()
    extra=set(inputs)
    gaps={k for k,w in rows.items() if w["outer_ref"] and not w["outer_address"]}
    plain={k for k in types if rows[k]["boundary"]=="noktalamasız" and rows[k]["outer_path"]=="True"
           and types[k]["retry_hit"]=="False"}
    require(len(refs)==len(rows)==21 and {r["address"]for r in refs}==rows.keys()==review.keys() and
            extra==types.keys()==rows.keys()-prior and len(extra)==18 and len(prior)==3 and
            len(gaps)==3 and len(plain)==13 and not plain&gaps and gaps|plain<=extra,"21, 3 ve 13")
    require(plain=={k for k,r in review.items()if r["group"]=="doğru yüklem, virgülsüz tür"} and
            all(t["first_hit"]=="True" for t in types.values()) and
            sum(t["retry_hit"]=="True" for t in types.values())==1,"P552 kararları")
    require(len(ctrl)==146 and sum(w["selected"]==w["gold"]for w in ctrl.values())==142 and
            prior=={k for k,w in ctrl.items()if w["role"]=="koşul"},"Kontrol")
    require(len(panel)==515 and sum(w["after"]=="True"for w in panel)==489 and
            all(w["same"]=="True" and w["proposal"]==w["cold"] and w["ids_after"]==w["cold_ids"]
                for w in panel),"P552 paneli")
    require(sum(w["phrase"]=="istedikleri takdirde" for w in rows.values())==1,"Çizgili kontrol")
    return dict(phase="P553",source_run=RUN.name,components=read(RUN/"sonuclar.json")["components"],
        main=21,added=18,overlap=3,controls=146,distinct=164,protect=142,separate=4,panel=515,protected=489,
        review="agent_draft",development_only=True,reference_stage="after_trace",
        missing=3,unmarked=13,initial=18,roles=dict(Counter(w["role"]for w in types.values())),groups=dict(Counter(w["group"]for w in refs)),
        scope_review=sum(v["scope_review"]for v in refs),**FLAGS)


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
    files.append(ROOT/"DEVAM-NOKTASI-P553.md")
    save(HERE/"preparation.json",dict(phase="P553",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P553",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P553 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),"P553")


if __name__=="__main__":
    build()
