"""P551 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from pathlib import Path
from experiments.p550_bildirim_ve_ortak_bas import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
RUN=PREV/"runs/20261223T154917106882Z"
PIN="d9f12076da5286546b6ac6ce483e7f907d4cd47a214d266845b18e32d5df4852"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
P549=old.RUN
INDEX=old.PREV/"adresler.json"
FLAGS=dict(old.FLAGS)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","takdirde_3.tsv","sayi_ve_yuklem.tsv",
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
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P550 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==54 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P550 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                PREV/"inceleme_7.tsv",INDEX,P549/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    ctrl={v["address"]:v for v in table(RUN/"kontrol_146.tsv")}
    panel=table(RUN/"panel_515.tsv")
    source=read(RUN/"oneriler.json")
    review={w["address"]for w in table(PREV/"inceleme_7.tsv")}
    refs=read(HERE/"referans.json")["targets"]
    focus={v["address"]for v in refs}
    separate={k for k,v in ctrl.items()if v["selected"]!=v["gold"]}
    require(len(ctrl)==146 and len(separate)==4 and len(review)==7 and len(focus)==len(refs)==3
            and focus|separate==review and not focus&separate and review<=ctrl.keys(),"3 + 4 ve 142")
    require(focus=={k for k,v in ctrl.items() if v["role"]=="koşul"} and
            set(read(INDEX)["assessment"])==ctrl.keys()==source["train"].keys(),"P550 dizini")
    require(all(source["train"][k]["selected"]==v["selected"]for k,v in ctrl.items()),"Başlangıç seçimi")
    require(len(panel)==515 and sum(w["after"]=="True"for w in panel)==489 and
            all(w["same"]=="True" and w["proposal"]==w["cold"] and w["ids_after"]==w["cold_ids"]
                for w in panel),"P550 paneli")
    return dict(phase="P551",source_run=RUN.name,components=read(RUN/"sonuclar.json")["components"],
        main=3,separate=4,controls=146,protect=142,rest=139,panel=515,protected=489,
        anchor_check="source position, surface and finite path",review="agent_draft",
        development_only=True,reference_stage="after_trace",**FLAGS)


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
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json","referans.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P551.md")
    save(HERE/"preparation.json",dict(phase="P551",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P551",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P551 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),"P551")


if __name__=="__main__":
    build()
