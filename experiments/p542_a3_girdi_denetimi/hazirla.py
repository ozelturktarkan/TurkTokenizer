"""Yalnız paket hazırlığı. Çalıştırma ve ölçüm BASLAT.cmd ile yapılır."""
from pathlib import Path
import ast
import csv
import gzip
import hashlib
import json

from .dosya import save

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREV=HERE.parent/"p541_gelecek_ve_kapanis"
RUN=PREV/"runs/20261223T010302296418Z"
OBS=HERE.parent/"p501_isaret_erisimi/runs/20261220T230533412489Z"
LEDGER=HERE.parent/"p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
SPLITS=HERE.parent/"p436_gorulmeyen_bicimler/runs/20261218T024728931980Z/bolumler.json"
TRAIN=ROOT/"results_architecture_p15/repaired-train.jsonl.gz"
BASE=ROOT/"results_architecture_p21"
NATIVE=BASE/"native-trained"
EXTRA=ROOT/"results_architecture_p17"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PIN="fbcf71ac4183d9ea5c855e3ed0bd966628dc06977a827bf90ec4ccc5e69ac798"
SPLIT="P542 · P15 TRAIN, P21 örnek ve aday satırları, P17 yardımcı girdileri"
FILES=("__init__.py","BASLAT.cmd","run.py","hazirla.py","dosya.py","girdi.py","izler.py",
       "egitim.py","olcum.py","rapor.py","kontrol.py","kosu_denetimi.py","hedefler.json","README.md","YONTEM.md")
OUTPUTS=("izler.jsonl.gz","girdiler.json","aktarim_98.tsv","roller.tsv","isaret_rol.tsv","ortusme.tsv",
         "kontrol_gruplari.tsv","risk_908.tsv","ayrik_ornekler.tsv","matris.json","sozlesme.json",
         "kontroller.json","result.json","SONUC.md")
ROLES=("ranker_fit","fit","threshold","assessment","excluded")
LEVELS={"B":3,"A":6,"C":3,"Y":44,"S":42}

def require(ok,msg):
    if not ok:
        raise ValueError(str(msg))

def digest(f):
    with f.open("rb") as fp:
        return hashlib.file_digest(fp,"sha256").hexdigest()

def rel(f):
    return f.resolve().relative_to(ROOT).as_posix()

def read(f):
    return json.loads(f.read_text(encoding="utf-8-sig"))

def stream(f):
    with (gzip.open if f.suffix==".gz" else open)(f,"rb") as fp:
        for line in fp:
            yield json.loads(line)

def table(f):
    with f.open("r",encoding="utf-8-sig",newline="") as fp:
        return list(csv.DictReader(fp,delimiter="\t"))

def export(f,rows):
    with f.open("w",encoding="utf-8-sig",newline="") as fp:
        out=csv.DictWriter(fp,fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
        out.writeheader()
        out.writerows(rows)

def pinned():
    sources={}
    def pin(f,h):
        k=rel(f)
        require(sources.get(k,h)==h and (k in sources or digest(f)==h),k)
        sources[k]=h
    proof=PREV/"kosu_inceleme_makbuzu.json"
    pin(proof,PIN)
    note=read(proof)
    pin(PREV/"preparation.json",note["preparation_sha256"])
    pin(RUN/"receipt.json",note["receipt_sha256"])
    meta=read(PREV/"preparation.json")
    rc=read(RUN/"receipt.json")
    require(note["run"]==RUN.name and rc["preparation"]==note["preparation_sha256"] and
            rc["a1_contract_id"]==meta["a1_contract_id"]==A1 and rc["checks"]==75 and
            len(rc["outputs"])==50 and not note["applied"] and not rc["sealed_test_used"],"P541 makbuzu")
    for base,items in ((ROOT,meta["sources"]),(ROOT,meta["package"]),(ROOT,note["additional_sources"]),
                       (PREV,note["outputs"]),(RUN,rc["outputs"])):
        for name,h in items.items():
            pin(base/name,h)
    for base,expected,files in [
        (BASE,"a478d7f0916196fb331a5d46ceac9cdeb02fc091755d7506449998bceeadf0d4",
         ["document-plan.json","matrix-verification.json","native-trained/example-metadata.jsonl.gz",
          "native-trained/training-labels.npz","native-trained/matrix-split.npz"]),
        (EXTRA,"884137fa701bc2daba7cd7f06835362c166081a6010e86b7a376f3a625860292",
         ["curriculum-train.npz","curriculum-train-labels.npz","curriculum-train-metadata.json","paired-train.npz"])]:
        receipt=base/"release-receipt.json"
        pin(receipt,expected)
        hashes={Path(k).as_posix():v for k,v in read(receipt)["artifact_sha256"].items()}
        for name in files:
            pin(base/name,hashes[name])
    lock=ROOT/"releases/p21-stable/lock.json"
    frozen=read(lock)["files_sha256"]
    for f in [lock,TRAIN,LEDGER,SPLITS,OBS/"izler.jsonl",OBS/"girdiler.json",OBS.parent.parent/"hedefler.json",
              ROOT/"a23/runtime.py",ROOT/"a23/protocol.json",ROOT/"path_ranker_p21.py",
              ROOT/"training_controls/architecture_p21/native_train.py",ROOT/"training_controls/architecture_p21/prepare.py",
              ROOT/"EGITIM-KARARI-P503.md"]:
        k=rel(f)
        pin(f,frozen.get(k,sources[k] if k in sources else digest(f)))
    return sources

def plan():
    from collections import Counter
    signals=table(RUN/"isaret_denetimi_98.tsv")
    groups=table(RUN/"dal_denetimi_62.tsv")
    require(len({z["feature"] for z in signals})==98 and Counter(z["level"] for z in signals)==LEVELS
            and len(groups)==62 and sum(bool(z["train"]) for z in signals)==12,"P541 envanteri")
    prior=read(PREV/"kosu_incelemesi.json")
    require(prior["next_reference"]=="ek41" and prior["next_protected"]==6982 and not prior["applied"]
            and len(table(PREV/"secici_908.tsv"))==908 and read(ROOT/"a23/protocol.json")["a1_contract_id"]==A1,
            "P541 referansı")
    train=read(OBS.parent.parent/"hedefler.json")["train"]
    matrix=read(BASE/"matrix-verification.json")["counts"]
    require((train["sentences"],train["tokens"],matrix["examples"],matrix["candidate_rows"])==
            (27512,364498,210096,944360),"TRAIN ve P21")
    return dict(phase="P542",levels=LEVELS,roles=ROLES,train=train,expected=dict(
        sentences=27512,tokens=364498,eligible=295907,held=55,signals=98,branches=62,
        examples=210096,rows=944360,exact=210010,projected=86,authored=576,overlap_pairs=6,
        excluded_sentences=11,prior_selection=908,prior_loss=83,prior_gain=17,protection=6982))

# Bu düzeltme, yalnız tamamlanmış ilk taramanın kaynaklarıyla uyumludur.
PREVIOUS=HERE/"runs/20261223T012923980832Z"
FIRST="2d44ff09029b0ea9bfd6508d7153347f612b9bfc7ba8e46c7982a42f1e6f92fc"
CHECKPOINT="c41e48bd19e14c8cc57621e43fe09c6b6f6f07ae9d689cec1dcfff625d44561b"


def recovery(sources,package):
    from zipfile import ZipFile
    archive=HERE/"revisions/r0.zip"
    require(digest(archive)=="bd9f961fdc60637e64b6daf08a7a99bf58aea945f1b1eeeebcf87f283d0792cf","İlk paket arşivi")
    with ZipFile(archive) as saved:
        original=saved.read(rel(HERE/"preparation.json"))
    require(hashlib.sha256(original).hexdigest()==FIRST,"İlk hazırlık")
    previous=json.loads(original)
    require(previous["sources"]==sources and previous["a1_contract_id"]==A1,"Tarama girdileri değişti")
    for name in ("__init__.py","girdi.py","izler.py","dosya.py","hedefler.json","BASLAT.cmd"):
        k=rel(HERE/name)
        require(previous["package"][k]==package[k],k+" tarama bağımlılığı")
    require(digest(PREVIOUS/"tarama.json")==CHECKPOINT and
            read(PREVIOUS/"run.json")["preparation"]==FIRST,"Önceki tarama kimliği")
    marker=read(PREVIOUS/"tarama.json")
    require(marker["preparation"]==FIRST and len(marker["checks"])==38,"İlk tarama sınamaları")
    files={rel(archive):digest(archive),rel(PREVIOUS/"tarama.json"):CHECKPOINT}
    for name,k in (("izler.jsonl.gz","trace_sha256"),("girdiler.json","control_sha256")):
        path=PREVIOUS/name
        require(digest(path)==marker[k],name+" kayıtlı özet")
        files[rel(path)]=marker[k]
    return dict(run=PREVIOUS.name,preparation=FIRST,checkpoint=CHECKPOINT,files=files)


def build():
    sources=pinned()
    goals=plan()
    for f in FILES:
        if f.endswith(".py"):
            compile((HERE/f).read_text(encoding="utf8"),f,"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    checks=[n.args[0].value for n in ast.walk(tree) if isinstance(n,ast.Call)
            and isinstance(n.func,ast.Name) and n.func.id=="check"]
    require(checks and len(set(checks))==len(checks),"Sınama adları")
    started=(HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==json.loads(json.dumps(goals)),"Önceki hedefler")
    else:
        save(HERE/"hedefler.json",goals)
    files=[HERE/f for f in FILES]+[ROOT/"DEVAM-NOKTASI-P542.md"]
    manifest=dict(phase="P542",split=SPLIT,source_run=RUN.name,a1_contract_id=A1,
                  inventory=dict(goals["expected"],checks=len(checks)),sources=sources,
                  package={rel(f):digest(f) for f in files},agent_draft=True,training_applied=False,
                  applied=False,calibration_applied=False,sealed_test_used=False,production_changed=False)
    tag=HERE/"preparation.json"
    manifest["resume"]=recovery(sources,manifest["package"])
    if started and read(tag)!=manifest:
        require(digest(tag)==FIRST and (HERE/"LATEST_RUN.txt").read_text(encoding="utf8").strip()==PREVIOUS.name
                and not (HERE/"LATEST_COMPLETE.txt").exists() and not (PREVIOUS/"receipt.json").exists()
                and read(HERE/"status.json")==read(PREVIOUS/"status.json")
                and read(PREVIOUS/"status.json")["state"]=="FAILED"
                and read(PREVIOUS/"status.json")["preparation"]==FIRST,"Başlamış koşunun hazırlığı değiştirilemez")
    if not started or read(tag)!=manifest:
        save(tag,manifest)
        save(HERE/"status.json",dict(phase="P542",state="READY",experiment_started=False,
             run=None,preparation=digest(tag),message="P542 hazır. BASLAT.cmd doğrulanmış izlerle matris denetimine döner."))
    print("P542",manifest["inventory"],len(sources),"kaynak",len(files),"paket")

if __name__=="__main__":
    build()
