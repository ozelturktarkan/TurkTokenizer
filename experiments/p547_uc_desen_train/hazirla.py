"""Sadece imzalı girdi ve paket hazırlığı. Tarama kullanıcı başlatıcısındadır."""
from pathlib import Path
import ast
from experiments.p543_kontrollu_a3.dosya import read,table,digest,require,save,stream
from experiments.p546_ortak_baglam import hazirla as prior

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=prior.HERE
RUN=OLD/"runs/20261223T042144430688Z"
P545=prior.RUN
P542=HERE.parent/"p542_a3_girdi_denetimi"
HIST=P542/"runs/20261223T013539949913Z"
TRAIN=ROOT/"results_architecture_p15/repaired-train.jsonl.gz"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
PARENT=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
PIN="bcb70115840fb43784352d0617aee436c88e401d79ae2661d92ca925c41c5dde"
HIST_PIN="ca1173996e48c3a520cba774c46f70413ad38d24f4080e89ccaedcbbd1499492"
A1=prior.A1
FLAGS=dict(prior.FLAGS,gate_applied=False,bpe_applied=False)
PANELS=prior.PANELS
RULES={"head":"Sıfat-fiil ve sağ ad başı","quality":"Değerlendirme yüklemi","voice":"Etkin kök ve edilgen çatı"}
FOCUS=("DEV/3.194.32/124:135","DEV/3.124.41/181:193","P225/tr-guide:00000691:S038/24:29")
PARTS=tuple(f"train_{i:02d}.jsonl.gz" for i in range(1,7))
OUTPUTS=(*PARTS,"kontroller.json","panel.json","oneri_makbuzu.json","train_karsilastirma.tsv",
         "kayiplar.tsv","kazanimlar.tsv","panel_515.tsv","uc_ornek.json","UC-ORNEK.md","sonuclar.json","SONUC.md")
rel=prior.rel


def sources():
    pins={}
    def pin(p,want):
        name=rel(p)
        require(pins.get(name,want)==want and (name in pins or digest(p)==want),name)
        pins[name]=want
    f=OLD/"kosu_inceleme_makbuzu.json"
    pin(f,PIN)
    review=read(f)
    require(review["run"]==RUN.name and not review["applied"],"P546 inceleme")
    pin(OLD/"preparation.json",review["preparation_sha256"])
    pin(RUN/"receipt.json",review["receipt_sha256"])
    rc=read(RUN/"receipt.json")
    require(rc["preparation"]==review["preparation_sha256"] and rc["components"]["a1"]==A1 and
            not rc["applied"] and rc["checks"]==54,"P546 kimliği")
    prev=read(OLD/"preparation.json")
    for group in [review["outputs"],prev["package"],prev["sources"]]:
        for name,sha in group.items():
            pin(ROOT/name,sha)
    for name,sha in rc["outputs"].items():
        pin(RUN/name,sha)
    pin(HIST/"receipt.json",HIST_PIN)
    hist=read(HIST/"receipt.json")
    require(hist["phase"]=="P542" and hist["a1_contract_id"]==A1 and not hist["sealed_test_used"],"P542")
    pin(P542/"preparation.json",hist["preparation"])
    spec=read(P542/"preparation.json")
    for p in (TRAIN,LEDGER,PARENT,DELTA):
        pin(p,spec["sources"][rel(p)])
    for name in ("izler.jsonl.gz","girdiler.json","roller.tsv"):
        pin(HIST/name,hist["outputs"][name])
    return pins


def design():
    old=read(RUN/"sonuclar.json")
    t=read(HIST/"girdiler.json")
    panels=table(RUN/"karsilastirma_515.tsv")
    index={r["address"]:r for r in panels}
    require(len(index)==len(panels)==515 and sum(r["after"]=="True" for r in panels)==489
            and old["all_protected"] and old["counts"]["all"]["gain"]==5 and
            [index[k]["raw"] for k in FOCUS]==["ettiklerini","vardıklarını","ister"],"P546 kapsamı")
    require(t["sentences"]==27512 and sum(t["counts"].values())==364498 and t["counts"]["uygun"]==295907
            and t["counts"]["kontrol"]==55 and t["cache"]==dict(parent=66417,delta=6061,replaced=5331),"P542")
    return dict(phase="P547",source_run=RUN.name,train_run=HIST.name,models=old["components"],
        train=t,panels={"DEV":dict(n=412,protect=390),"P225":dict(n=103,protect=99)},
        n=515,protected=489,near=25,missing=15,rules=RULES,diagnostics=FOCUS,
        baseline="P185 A3",selection="P546 fixed three comparisons only",
        new_root="lemma outside all 515 candidate lists",development_only=True,**FLAGS)


def build():
    require(not (HERE/"runs").exists(),"P547 koşusu mevcut")
    pins=sources()
    plan=design()
    save(HERE/"plan.json",plan)
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    names=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
           and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(names and len(set(names))==len(names),"Sınama adları")
    files.extend(HERE/name for name in ("BASLAT.cmd","README.md","plan.json"))
    files.append(ROOT/"DEVAM-NOKTASI-P547.md")
    save(HERE/"preparation.json",dict(phase="P547",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f) for f in files},checks=len(names)+54,experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P547",state="READY",run=None,experiment_started=False,
         preparation=digest(HERE/"preparation.json"),message="P547 hazır. Kullanıcı başlatacak.",**FLAGS))
    print(len(files),len(pins),len(names)+54,plan["train"]["counts"],plan["panels"])


if __name__=="__main__":
    build()
