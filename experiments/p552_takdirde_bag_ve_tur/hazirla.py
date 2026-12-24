"""P552 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p551_sayi_obegi_ve_yuklem import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
RUN=PREV/"runs/20261223T160546384194Z"
PIN="648559d42d61c95af65cfc451ea269e439d9bdac65b129eff160f4bd8647a9f8"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
P549,INDEX=old.P549,old.INDEX
BASE=ROOT/"experiments/p547_uc_desen_train/runs/20261223T044354851979Z/train_karsilastirma.tsv"
FLAGS=dict(old.FLAGS)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","takdirde_21.tsv","aday_izleri.tsv","tur_18.tsv",
         "ayri_4.tsv","kontrol_146.tsv","panel_515.tsv","BAGLANTILAR.md","sonuclar.json","SONUC.md")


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
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P551 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==78 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P551 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                BASE,PREV/"takdirde_18.tsv",INDEX,P549/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    ctrl={v["address"]:v for v in table(RUN/"kontrol_146.tsv")}
    panel=table(RUN/"panel_515.tsv")
    initial={w["address"]:w for w in table(BASE)}
    added=table(PREV/"takdirde_18.tsv")
    prior={w["address"]for w in table(RUN/"takdirde_3.tsv")}
    extra={w["address"]for w in added}
    refs=read(HERE/"referans.json")["targets"]
    require(len(added)==len(extra)==18 and not extra&ctrl.keys() and len(prior)==3 and
            len(refs)==21 and {r["address"]for r in refs}==extra|prior,"18 + 3")
    require(len(ctrl)==146 and sum(w["selected"]==w["gold"]for w in ctrl.values())==142 and
            prior=={k for k,w in ctrl.items()if w["role"]=="koşul"},"Kontrol")
    require(len(panel)==515 and sum(w["after"]=="True"for w in panel)==489 and
            all(w["same"]=="True" and w["proposal"]==w["cold"] and w["ids_after"]==w["cold_ids"]
                for w in panel),"P551 paneli")
    jobs={}
    for v in added:
        k=v["address"]
        x=initial[k]
        require(x["result"]=="loss" and x["before"]==x["reference"]!=x["after"] and
                x["ids_before"]==x["ids_after"] and x["context"]==v["context"] and
                x["role"]==v["role"] and x["document"]==v["document"],k+" P547")
        jobs[k]=dict(doc=x["document"],raw=x["raw"],first=x["before"],later=x["after"])
    # Başlangıç anahtarları dışında hiçbir etiket veya inceleme notu taşınmaz.
    save(HERE/"girdiler.json",jobs)
    return dict(phase="P552",source_run=RUN.name,components=read(RUN/"sonuclar.json")["components"],
        main=21,added=18,overlap=3,controls=146,distinct=164,protect=142,separate=4,panel=515,protected=489,
        review="agent_draft",development_only=True,reference_stage="after_trace",
        roles=dict(Counter(w["role"]for w in added)),groups=dict(Counter(w["group"]for w in refs)),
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
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json","referans.json","girdiler.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P552.md")
    save(HERE/"preparation.json",dict(phase="P552",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P552",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P552 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),"P552")


if __name__=="__main__":
    build()
