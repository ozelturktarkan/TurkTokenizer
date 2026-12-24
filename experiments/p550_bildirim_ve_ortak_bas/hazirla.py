"""P550 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p549_kok_ve_yan_cumle import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
RUN=PREV/"runs/20261223T055503037884Z"
PIN="77b867202921e1edc8daf7748fb01e39c69df0bd25955a0f0d7c86a2d80a476a"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
GROUPS={"yeni kayıp":3,"açık fırsat":5,"kazanım":2}
FLAGS=dict(old.FLAGS)
OUTPUTS=("kontroller.json","oneriler.json","oneri_makbuzu.json","hedef_10.tsv",
         "kok_4.tsv","kontrol_146.tsv","panel_515.tsv","ETIKETLER.md","sonuclar.json","SONUC.md")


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
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P549 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==57 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P549 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                PREV/"oncelikli_10.tsv",PREV/"adresler.json",old.RUN/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    focus=table(PREV/"oncelikli_10.tsv")
    ctrl={v["address"]:v for v in table(RUN/"kontrol_146.tsv")}
    panel=table(RUN/"panel_515.tsv")
    data=read(RUN/"oneriler.json")
    stats=read(RUN/"sonuclar.json")
    keys={w["address"]for w in focus}
    require(len(keys)==10 and len({k.rsplit("/",1)[0]for k in keys})==9 and
            Counter(w["group"]for w in focus)==GROUPS and keys<=ctrl.keys(),"10 hedef")
    require(len(ctrl)==146 and sum(v["selected"]==v["gold"]for v in ctrl.values())==137 and
            sum(ctrl[k]["selected"]==ctrl[k]["gold"]for k in keys)==2,"137 kontrol")
    require(len(panel)==515 and stats["panel"]["all"]["exact"]==stats["panel"]["all"]["cold_exact"]==489
            and all(w["same"]=="True" and w["proposal"]==w["cold"] and
                    w["ids_after"]==w["cold_ids"]for w in panel),"İki panel başlangıcı")
    # P549'un etiket içermeyen TRAIN dizinini kullan. On hedefin kimliği karar işlevine gitmez.
    require(set(read(PREV/"adresler.json")["assessment"])==ctrl.keys() and
            all(data["train"][k]["first"]==v["first"] and data["train"][k]["selected"]==v["selected"]
                for k,v in ctrl.items()),"İç karşılaştırma dizini")
    return dict(phase="P550",source_run=RUN.name,components=stats["components"],groups=GROUPS,
        main=10,sentences=9,controls=146,protect=137,overlap=10,other=136,panel=515,protected=489,
        root_review=4,review="agent_draft",development_only=True,reference_stage="after_trace",**FLAGS)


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
    files.append(ROOT/"DEVAM-NOKTASI-P550.md")
    save(HERE/"preparation.json",dict(phase="P550",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P550",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P550 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),GROUPS)


if __name__=="__main__":
    build()
