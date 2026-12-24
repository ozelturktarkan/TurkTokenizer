"""P558 hazırlığı. Kaynaklar, kimlikler ve tarif sabitlenir. Veri taranmaz."""
from pathlib import Path
from experiments.p557_eylem_adi_ve_yuklem import hazirla as prev
from experiments.p543_kontrollu_a3 import hazirla as arch
from experiments.p543_kontrollu_a3.dosya import read, digest, save, require

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RUN=prev.HERE/"runs/20261223T174056699069Z"
REVIEW="e18d47738df0f24b61d58c5c6cb5d4d8bd879a80ee1de51780d6cd425eaf7eb6"
P543=arch.HERE/"runs/20261223T023458394706Z"
P185=HERE.parent/"p544_a3_katki_ayrimi/p185_taban.json"
A1,rel=arch.A1,arch.rel
FLAGS=dict(prev.FLAGS, training_authorized=False, calibration_authorized=False)
ROLES=("ranker_fit","fit","threshold","assessment","excluded")
OUTPUTS=("aday_kapsami.tsv","roller.tsv","ayrim.tsv","korumalar.tsv","ic_referans.tsv",
         "a3_dizin.tsv.gz","a2_havuz.tsv.gz","yardimci_576.tsv","egitim_taslagi.json","sonuclar.json","SONUC.md")


def sources():
    pins={}
    def pin(f,want):
        k=rel(f)
        require(pins.get(k,want)==want and (k in pins or digest(f)==want),k)
        pins[k]=want
    review=prev.HERE/"kosu_inceleme_makbuzu.json"
    pin(review,REVIEW)
    note=read(review)
    pin(prev.HERE/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    proof=read(RUN/"receipt.json")
    require(proof["checks"]==178 and proof["preparation"]==note["preparation_sha256"]
            and note["run"]==RUN.name and not proof["applied"],"P557 makbuzu")
    for items in (note["outputs"],note["additional_sources"]):
        for k,v in items.items():
            pin(ROOT/k,v)
    for k,v in proof["outputs"].items():
        pin(RUN/k,v)
    older=read(prev.HERE/"preparation.json")["sources"]
    for f in (arch.HERE/"preparation.json",P543/"receipt.json",P185,prev.BASE,
              arch.RUN/"roller.tsv",arch.RUN/"izler.jsonl.gz",arch.LEDGER):
        pin(f,older[rel(f)])
    receipt=read(P543/"receipt.json")
    require(receipt["preparation"]==digest(arch.HERE/"preparation.json") and
            receipt["a1_contract_id"]==A1,"P543 makbuzu")
    for k in ("A/manifest.json","A/weights.npy","A/vocabulary.json","B/manifest.json",
              "kararlar.tsv.gz","a2_plani.json"):
        pin(P543/k,receipt["outputs"][k])
    frozen=read(arch.HERE/"preparation.json")
    for k in ("kontrol_100.tsv","diger_808.tsv","plan.json","hazirla.py","dosya.py","run.py"):
        f=arch.HERE/k
        pin(f,frozen["package"][rel(f)])
    for f in (arch.SPLITS,arch.LEDGER,ROOT/"context_p21.py",ROOT/"stable_p21.py",arch.RUN/"matris.json",arch.RUN/"roller.tsv",
              arch.RUN/"izler.jsonl.gz",ROOT/"a23/runtime.py",ROOT/"a23/protocol.json",
              ROOT/"releases/p21-stable/lock.json",ROOT/"path_ranker_p21.py",
              arch.NATIVE/"example-metadata.jsonl.gz",arch.NATIVE/"training-labels.npz",
              arch.NATIVE/"matrix-split.npz",arch.AUX/"curriculum-train-metadata.json",
              arch.AUX/"curriculum-train-labels.npz",arch.AUX/"curriculum-train.npz"):
        pin(f,frozen["sources"][rel(f)])
    for k,v in read(P185)["component_files"].items():
        pin(ROOT/k,v)
    for k,v in read(prev.HERE/"preparation.json")["package"].items():
        if k.endswith("/hazirla.py"):
            pin(ROOT/k,v)
    return pins


def plan():
    prior=read(arch.HERE/"plan.json")
    base=read(P185)
    comp=read(RUN/"receipt.json")["components"]
    a=read(P543/"A/manifest.json")
    require(comp["panel_reference"]==base["components"] and a["model_id"]==comp["inner_A"]
            and comp["a1"]==base["components"]["a1"]==prior["a1_contract_id"]==A1,"A1 ve model kimlikleri")
    return dict(phase="P558",components=comp,scope="TRAIN",policy="P21_UNCHANGED",
        roles=prior["roles"],reference=prior["expected"],optimizer_reference=prior["optimizer"],
        source_run=RUN.name,source_543=P543.name,stable="P21",experimental_baseline="P185",
        control_rule="P543 908 + P547 403 + P557 42/22/146, address union and matching sentence content",
        reserved_for_regression=["DEV","P225","P557 panel","assessment"],
        training_order=["frozen_A1","A3","paired_A2_fit","threshold","assessment","regression"],
        metrics=read(ROOT/"a23/protocol.json")["evaluation"],**FLAGS)


def build():
    backup=HERE/"ilk_hazirlik"
    pointer=backup/"devam.json"
    require(digest(pointer)=="e0e2ceb8ef65140542fa42c5c251362373cc5cc8aac4165ff367cb8604600fc3","Devam kimliği")
    resume=read(pointer)
    src=HERE/"runs"/resume["run"]
    require(list((HERE/"runs").iterdir())==[src] and read(src/"status.json")["state"]=="FAILED"
            and not (src/"receipt.json").exists(),"Yalnızca kapanmamış ilk koşu")
    pins=sources()
    for folder,entries in ((src,resume["files"]),(backup,resume["archive"])):
        for name,want in entries.items():
            require(digest(folder/name)==want,name)
            pins[rel(folder/name)]=want
    pins[rel(pointer)]=digest(pointer)
    save(HERE/"plan.json",plan())
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    files.extend([HERE/"BASLAT.cmd",HERE/"README.md",HERE/"plan.json",ROOT/"DEVAM-NOKTASI-P558.md"])
    save(HERE/"preparation.json",dict(phase="P558",source_run=RUN.name,a1_contract_id=A1,sources=pins,
        package={rel(f):digest(f) for f in files},recovery=resume,experiment_started=False,**FLAGS))
    save(HERE/"status.json",dict(phase="P558",state="READY",run=None,experiment_started=False,
        preparation=digest(HERE/"preparation.json"),message="P558 dokuz dosyadan raporlamaya hazır. TRAIN taraması tekrarlanmayacak.",**FLAGS))
    print("P558",len(files),"paket dosyası",len(pins),"kaynak",digest(HERE/"preparation.json"))


if __name__=="__main__":
    build()
