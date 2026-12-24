"""Salt okunur P571 kaynakları ile P572 dosyalarının bütünlük denetimi."""
from datetime import datetime,timezone
from pathlib import Path
import sys
import sysconfig
from experiments.p543_kontrollu_a3.dosya import digest,read,require

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=HERE.parent/"p571_ortak_motor"
RUN=OLD/"runs/20261224T015500786974Z"
STAMP="f076606af9824a2a1bb6cac665b4f71943f32f69d85331cc11daeb5427a57c3d"
LOCK="releases/p21-stable/lock.json"
A1="5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
NAME="turktokenizer_p571"
VERSION="0.2.0rc1"
TAG="cp311-cp311-win_amd64"
DIST=f"{NAME}-{VERSION}"
WHEEL=f"{DIST}-{TAG}.whl"
ARCHIVE=f"TurkTokenizer-P571-{VERSION}-win64.zip"
DEPS={"numpy-1.26.4-"+TAG+".whl":"cd25bcecc4974d09257ffcd1f098ee778f7834c3ad767fe5db785be9a4aa9cb2",
      "scipy-1.14.1-"+TAG+".whl":"716e389b694c4bb564b4fc0c51bc84d381735e0d39d3f26ec1af2556ec6aad94"}
FLAGS=dict(training_applied=False,calibration_applied=False,threshold_search=False,
           production_changed=False,labels_changed=False,sealed_test_used=False,
           independent_result=False,published=False,development_only=True)
RAW=("results_architecture_p21/dev-aligned-source.jsonl.gz","experiments/p225_blind_paths/panel.json")
FILES=(ARCHIVE,ARCHIVE+".sha256",WHEEL,"paket.json","kurulum.json","karsilastirma.json","sonuclar.json","SONUC.md")
def now():
    return datetime.now(timezone.utc).isoformat()

def assets():
    a="experiments/p184_compound_gate/runs/20261201T133902430807Z/"
    b="experiments/p181_path_support/"
    c="experiments/p561_iki_a3_9_3/"
    d="experiments/p562_iki_a2_kalibrasyon/"
    best=c+"runs/20261223T190330250198Z/"
    pair=d+"runs/20261223T201742946363Z/"
    return {LOCK,"experiments/p571_ortak_motor/motor.json","experiments/p180_bulk_admission/results/model.json",
            "experiments/p185_plural_owner/preparation.json",c+"preparation.json",c+"plan.json",
            d+"preparation.json",pair+"esikler.json",pair+"siklik.json.gz",
            *(a+x+".json" for x in ("gate","train-pairs","receipt")),
            *(b+x+".json" for x in ("train-support","context-support","gate","islev/train","islev/gate","birlesik/gate")),
            *(best+arm+"/"+x for arm in "AB" for x in ("best.npy","weights.npy","manifest.json")),
            *(pair+arm+"/model.json" for arm in "AB")}

def check(base,hashes):
    for k,h in hashes.items():
        path=(base/k).resolve()
        require(path.is_relative_to(base) and path.is_file() and digest(path)==h,k)

def reference():
    require(digest(OLD/"kosu_inceleme_makbuzu.json")==STAMP,"P571 incelemesi")
    review=read(OLD/"kosu_inceleme_makbuzu.json")
    require(review["run"]==RUN.name and not review["rerun"] and
            digest(OLD/"preparation.json")==review["preparation_sha256"] and
            digest(RUN/"receipt.json")==review["receipt_sha256"],"P571 kaynakları")
    parent=read(OLD/"preparation.json")
    receipt=read(RUN/"receipt.json")
    require(receipt["phase"]=="P571" and receipt["preparation"]==review["preparation_sha256"]
            and receipt["a1_contract_id"]==A1 and not receipt["sealed_test_used"],"P571 makbuzu")
    check(RUN,{k:receipt["outputs"][k] for k in ("sonuclar.json","iz_makbuzu.json")})
    require(read(RUN/"sonuclar.json")["evaluation"]["exact"],"P571 eşitliği")
    known={**parent["sources"],**parent["package"]}
    check(ROOT,{k:known[k] for k in (*RAW,LOCK)})
    lock=read(ROOT/LOCK)
    require(len(lock["files_sha256"])==166 and lock["a1_contract_id"]==A1 and
            lock["vocabulary_size"]==345127,"P21 sözleşmesi")
    return known,lock["files_sha256"],receipt

def verify(tag):
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11)
            and sysconfig.get_platform()=="win-amd64","CPython 3.11 x64 Windows")
    require(tag==digest(HERE/"preparation.json"),"P572 hazırlığı")
    prep=read(HERE/"preparation.json")
    require(prep["phase"]=="P572" and prep["source_run"]==RUN.name and
            prep["review"]==STAMP and prep["archive"]==ARCHIVE,"P572 sürümü")
    # İlk koşunun parti kimlikleri özgün hazırlık makbuzuna bağlı.
    # Arşivlenen üç kaynağı da rapor düzeltmesinin güncel sürümlerini de denetle.
    patch=read(HERE/"rapor_duzeltmesi.json")
    changed={"run.py","kiyas.py","hazirla.py"}
    require(patch["preparation"]==tag and set(patch["files"])==changed,"P572 rapor düzeltmesi")
    check(HERE/"ilk_hazirlik",{"preparation.json":tag,**{k:prep["package"][k] for k in changed}})
    check(HERE,{**prep["package"],**patch["files"]})
    plan=read(HERE/"plan.json")
    known,locked,receipt=reference()
    spec=plan["runtime"]
    files=spec["files"]
    require(spec["engine"]==receipt["engine"] and spec["models"]==receipt["models"]
            and spec["version"]==VERSION and spec["phase"]=="P571","P571 bileşenleri")
    require(plan["wheels"]==DEPS and len(plan["notices"])==9,"Bağımlılıklar")
    check(HERE/"kaynak_wheels",DEPS)
    require(set(files)-locked.keys()==set(plan["code"])|assets() and
            all(k.endswith(".py") for k in plan["code"]) and
            not (set(RAW)&files.keys()) and set(locked.items())<=files.items(),"P572 kapsamı")
    check(ROOT,files)
    for key,h in files.items():
        require(known.get(key,h)==h,key+" P571")
    require(set(read(OLD/"motor.json")["files"].items())<=files.items(),"P571 motor kaynakları")
    return plan,receipt
