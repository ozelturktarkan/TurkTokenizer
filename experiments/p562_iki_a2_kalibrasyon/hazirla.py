"""P562 hazırlık ve sabit kaynak denetimi. Model kurmaz."""
import ast
import hashlib
import json
from datetime import datetime,timezone
from pathlib import Path

from experiments.p543_kontrollu_a3.dosya import atomic,digest,read,require,save,table
from experiments.p543_kontrollu_a3.hazirla import LEDGER
from experiments.p561_iki_a3_9_3.hazirla import HERE as P561,ROOT,PLAN,INDEX,A1,ARMS,rel

HERE=Path(__file__).resolve().parent
RUN=P561/"runs/20261223T190330250198Z"
REVIEW="26feecd9946911d3aeb51066d4ad3adbc61543754130a8e500bd3797a9311de8"
A3_TAG="df493e852a1760c95eadccc0c5d9c2e3c80cb318c9a3894b79f61b8aa4712626"
PARENT=ROOT/"results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"
DELTA=ROOT/"results_architecture_p21/candidate-delta.jsonl.gz"
LOCK=ROOT/"releases/p21-stable/lock.json"
SCOPE="P562_P561_A2_AB_TRAIN_ONLY"
ROLES=("fit","threshold","assessment")
COUNTS={"fit":(5944,221,9),"threshold":(6800,224,32),"assessment":(4809,180,6)}
FLAGS=dict(a3_training=False,a1_changed=False,labels_changed=False,production_changed=False,
           sealed_test_used=False,independent_result=False,automatic_selection=False,
           applied=False,dev_used=False,web_used=False,panel_retested=False)
FILES=("kontroller.json","siklik.json.gz","havuz.json","fit.json","esikler.json",
       "degerlendirme.tsv.gz","degisimler.tsv","guven.tsv","belgeler.tsv",
       "karsilastirma.tsv","sonuclar.json","SONUC.md")+tuple(
       a+"/"+f for a in ARMS for f in ("oof.tsv.gz","uyarlama.json","esik.tsv.gz","model.json"))

def now():
    return datetime.now(timezone.utc).isoformat()

def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,
             separators=(",",":"),allow_nan=False).encode()).hexdigest()

def sources():
    src={}
    def pin(f,expected):
        k=rel(f)
        require(src.get(k,expected)==expected and (k in src or digest(f)==expected),k)
        src[k]=expected
    stamp=P561/"kosu_inceleme_makbuzu.json"
    pin(stamp,REVIEW)
    review=read(stamp)
    pin(P561/"preparation.json",A3_TAG)
    pin(RUN/"receipt.json",review["receipt_sha256"])
    receipt=read(RUN/"receipt.json")
    require(receipt["preparation"]==review["preparation_sha256"]==A3_TAG and
            receipt["training_applied"] and not receipt["calibration_applied"] and
            receipt["a1_contract_id"]==A1 and review["run"]==RUN.name,"P561")
    for group in ("package","sources"):
        for k,h in read(P561/"preparation.json")[group].items():
            pin(ROOT/k,h)
    for k,h in receipt["outputs"].items():
        pin(RUN/k,h)
    for k,h in review["outputs"].items():
        pin(ROOT/k,h)
    for f,h in ((LEDGER,"532310419ed06272a0c3af35f22e7827b60b34c2123e4e4c1ec8bb61103a18ec"),
                (PARENT,"dd2c402c49f7d7e3460f82b1c2cbf0cb4ccdae1b980b7fbd193f75c55a427710"),
                (DELTA,"197c79e8d84159d2c39c34a790e0d0ae5dd6ff2b9b1314b6c940e2c24a09c9d1")):
        pin(f,h)
    for f in (INDEX/"a2_havuz.tsv.gz",PLAN/"plan.json",PLAN/"belge_rolleri.tsv",LOCK,ROOT/"a23/runtime.py"):
        require(rel(f) in src,rel(f))
    for k in ("confidence_p21.py","confidence_p17.py","context_evidence_p21.py","pipeline_p21.py",
              "boundary_p21.py","codec_p21.py","training_controls/architecture_p21/gate_train.py"):
        pin(ROOT/k,read(LOCK)["files_sha256"].get(k,digest(ROOT/k)))
    return src,receipt["models"]

def spec():
    p=read(PLAN/"plan.json")
    return dict(phase="P562",scope=SCOPE,a1_contract_id=A1,a3_preparation=A3_TAG,
                models=read(RUN/"receipt.json")["models"],a2=p["a2"],evaluation=p["evaluation"],
                pool_counts={s:list(v) for s,v in COUNTS.items()},**FLAGS)

def build():
    require(not (HERE/"runs").exists() and not (HERE/"onay.json").exists(),"P562 zaten hazır")
    src,models=sources()
    config=spec()
    require(all(sum(COUNTS[k][:2])==config["a2"][k+"_prepool"] and
                COUNTS[k][2]==config["a2"]["outside_labels"][k] for k in ROLES),"P560 sayıları")
    save(HERE/"plan.json",config)
    files=sorted(HERE.glob("*.py"))
    for f in files:
        compile(f.read_text("utf8"),str(f),"exec")
    t=ast.parse((HERE/"kontrol.py").read_text("utf8"))
    names=[node.args[0].value for node in ast.walk(t) if isinstance(node,ast.Call)
           and isinstance(node.func,ast.Name) and node.func.id=="check"]
    require(names and len(names)==len(set(names)),"Denetim adları")
    files.extend([HERE/"plan.json",HERE/"BASLAT.cmd",HERE/"README.md",ROOT/"DEVAM-NOKTASI-P562.md"])
    save(HERE/"preparation.json",dict(phase="P562",scope=SCOPE,a1_contract_id=A1,models=models,
         checks=len(names),sources=src,package={rel(f):digest(f) for f in files},**FLAGS))
    print("P562",len(files),len(src),len(names),digest(HERE/"preparation.json"))

def authorize(tag):
    a=read(HERE/"onay.json")
    require(a["phase"]=="P562" and a["approved"] is True and a["scope"]==SCOPE and
            a["runner"]=="user" and a["arms"]==list(ARMS) and a["preparation"]==tag==digest(HERE/"preparation.json")
            and a["calibration_authorized"] is True and a["threshold_search_authorized"] is True
            and a["models"]==read(RUN/"receipt.json")["models"] and a["a1_contract_id"]==A1
            and a["a3_training_authorized"] is False and a["production_authorized"] is False,"P562 onay kapsamı")

def verify(tag):
    authorize(tag)
    info=read(HERE/"preparation.json")
    require(info["scope"]==SCOPE and info["a1_contract_id"]==A1 and
            info["models"]==read(RUN/"receipt.json")["models"] and read(HERE/"plan.json")==spec(),"Plan")
    for section in ("sources","package"):
        for k,h in info[section].items():
            require(rel(ROOT/k)==k and digest(ROOT/k)==h,k)
    return info
