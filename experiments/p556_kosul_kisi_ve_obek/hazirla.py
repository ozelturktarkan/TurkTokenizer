"""P556 · Salt okunur kaynakları sabitle. Model, sınama veya deney çalıştırmaz."""
import ast
import json
from collections import Counter
from pathlib import Path
from experiments.p555_soru_parcacigi_ve_yuklem import hazirla as old
from experiments.p543_kontrollu_a3.dosya import read,table,stream,save,require,digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=old.HERE
INPUT=old.INPUT
NATURAL="2.1.1243/1"
RUN=PREV/"runs/20261223T170913994281Z"
PIN="be27c97420349ec2faf4e4a03ae29c668dae26addd9a7c1baa4e51ed269c74f2"
A1,rel,TRAIN,LEDGER=old.A1,old.rel,old.TRAIN,old.LEDGER
P545,P546=old.P545,old.P546
PARENT,DELTA=old.PARENT,old.DELTA
P549,INDEX=old.P549,old.INDEX
BASE=ROOT/"experiments/p547_uc_desen_train/runs/20261223T044354851979Z/train_karsilastirma.tsv"
FLAGS=dict(old.FLAGS)
OUTPUTS=("tarama.json","gecisler.tsv","ciftler.tsv","koruma_22.tsv","dagilim.tsv","kaynak_dagilimi.tsv","karsit_tur.tsv","kollar.tsv","kontroller.json","oneriler.json","oneri_makbuzu.json","takdirde_21.tsv","aday_izleri.tsv","tur_18.tsv",
         "soru_2.tsv","koruma_17.tsv","karsit_9.tsv","sifat_fiil_110.tsv","ayri_4.tsv","kontrol_146.tsv","panel_515.tsv","BAGLANTILAR.md","sonuclar.json","SONUC.md")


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
    require(note["run"]==RUN.name and not note["applied"] and not note["labels_changed"],"P555 incelemesi")
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    pkg=read(PREV/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==note["preparation_sha256"] and receipt["checks"]==75 and
            receipt["components"]["a1"]==A1 and not receipt["applied"],"P555 koşusu")
    for group in (pkg["sources"],pkg["package"],note["outputs"],note["additional_sources"]):
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in receipt["outputs"].items():
        pin(RUN/name,sha)
    for src in (TRAIN,LEDGER,PARENT,DELTA,P545/"p185.json",P546/"girdiler.json",
                BASE,PREV/"kisi_ve_tur_22.tsv",INPUT/"girdiler.json",INPUT/"referans.json",INDEX,P549/"oneriler.json"):
        require(rel(src)in pins,rel(src))
    return pins


def plan():
    ref=table(PREV/"kisi_ve_tur_22.tsv")
    known={r["address"]for r in ref}
    targets=table(RUN/"takdirde_21.tsv")
    extra=table(RUN/"tur_18.tsv")
    control=table(RUN/"kontrol_146.tsv")
    panel=table(RUN/"panel_515.tsv")
    require(len(known)==len(ref)==22 and len(targets)==21 and
        known=={w["address"]for w in targets}|{NATURAL} and
        len({w["address"]for w in control}&known)==3,"22 doğal koşul")
    require(len(extra)==18 and sum(w["retry"]==w["gold"] for w in extra)==17 and
        all(w["selected"]==w["gold"]for w in extra) and
        len(control)==146 and sum(w["selected"]==w["gold"]for w in control)==142 and
        len(panel)==515 and sum(w["after"]=="True" for w in panel)==489,"P555 koruma")
    require(all(w["proposal"]==w["cold"] and w["ids_after"]==w["cold_ids"]for w in panel)
        and read(RUN/"sonuclar.json")["panel"]["scope_count"]==0,"Panel başlangıçları")
    return dict(phase="P556",source_run=RUN.name,components=read(RUN/"sonuclar.json")["components"],
        train_sentences=27512,forms=["takdirde","hâlinde","halinde","durumunda"],known=22,
        initial=18,protected_retry=17,controls=146,protect=142,panel=515,protected=489,
        contrast=9,protected_adj=110,reference_stage="after_trace",development_only=True,
        review="agent_draft",comparisons=["P555","kişi","birlikte"],**FLAGS)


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
    old_count=read(RUN/"receipt.json")["checks"]
    names=["P555 · "+v for v in read(RUN/"kontroller.json")["checks"]]+names
    require(old_count==75 and len(names)==len(set(names)),"P555 ve P556 sınama adları")
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P556.md")
    save(HERE/"preparation.json",dict(phase="P556",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f)for f in files},checks=len(names),experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P556",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P556 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names),"P556")


if __name__=="__main__":
    build()
