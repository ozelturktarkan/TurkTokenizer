"""P543 ve karşılaştırma kaynaklarını sabitler. Model puanlamaz."""
import ast
import csv
import gzip
from collections import Counter
from pathlib import Path
from experiments.p543_kontrollu_a3.dosya import read, table, require, digest, save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p543_kontrollu_a3"
SOURCE = PREV / "runs/20261223T023458394706Z"
PIN = "f173076842af29f450c9507ca65e85f1d2acd33b2b78ee0f3571ea5485b47daf"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
ROLES = ("assessment","fit","threshold")
FAMILIES = ("madan_bicimi","ca_bicimi")
HISTORY = ("p185_plural_owner/runs/20261201T144819024492Z",
           "p200_fresh_docs/runs/20261206T044450259676Z",
           "p225_blind_paths/runs/20261210T090827704281Z")
FILES = ("__init__.py","hazirla.py","katki.py","kontrol.py","ozet.py","run.py","BASLAT.cmd",
         "README.md","TABAN.md","plan.json")
OUTPUTS = ("kontroller.json","izler.jsonl.gz","tarama.json","degisen_21.tsv","odak_307.tsv",
           "ozellik_20672.tsv","gruplar.tsv","kontrol_100.tsv","result.json","SONUC.md")


def rel(p):
    return p.resolve().relative_to(ROOT).as_posix()


def prior():
    with gzip.open(SOURCE/"kararlar.tsv.gz","rt",encoding="utf8",newline="") as fp:
        yield from csv.DictReader(fp,delimiter="\t")


def sources():
    result = {}
    def pin(f,expected=None):
        key=rel(f)
        if key not in result:
            result[key]=digest(f)
        require(expected is None or result[key]==expected,key)
    proof=PREV/"kosu_inceleme_makbuzu.json"
    pin(proof,PIN)
    review=read(proof)
    pin(PREV/"preparation.json",review["preparation_sha256"])
    pin(SOURCE/"receipt.json",review["receipt_sha256"])
    package=read(PREV/"preparation.json")
    receipt=read(SOURCE/"receipt.json")
    require(review["run"]==SOURCE.name and not review["rerun"] and
            receipt["preparation"]==review["preparation_sha256"] and receipt["checks"]==28 and
            receipt["a1_contract_id"]==A1 and receipt["training_applied"] and
            not any(receipt[k] for k in ("production_changed","sealed_test_used","calibration_applied")),
            "P543 kapsamı")
    for folder,files in ((ROOT,package["package"]),(ROOT,package["sources"]),(SOURCE,receipt["outputs"]),
                         (PREV,review["outputs"]),(ROOT,review["additional_sources"])):
        for key,h in files.items():
            pin(folder/key,h)
    pin(PREV/"onay.json",receipt["approval"])
    require(read(PREV/"status.json")["state"]=="COMPLETE" and len(receipt["outputs"])==15,"P543 tamamlanması")
    return result


def historical():
    evidence={}
    results=[]
    for sub in HISTORY:
        folder=HERE.parent/sub
        rc=read(folder/"receipt.json")
        for f in ("receipt.json","SONUC.md","result.json"):
            h=digest(folder/f)
            if f!="receipt.json":
                require(rc["outputs"][f]==h,sub+" "+f)
            evidence[rel(folder/f)]=h
        results.append(read(folder/"result.json"))
    h,news,web=results
    c=news["cells"]["new_new"]
    full=ROOT/"results_architecture_p21/native-trained/model/manifest.json"
    manifest=read(full)
    require(manifest["natural_examples"]==210096 and manifest["weights_sha256"] in h["a3"].split(":"),
            "P185 içindeki P21 tam A3")
    evidence[rel(full)]=digest(full)
    require(h["a1"]==A1 and c["docs"]==512 and [a["seed"] for a in c["rows"]]==[201,202,203]
            and all(a["delta"]<0 for a in c["rows"]) and
            abs(100*(1-c["means"]["P185"]/c["means"]["BPE"])-c["relative_gain_percent"])<1e-9 and
            web["metrics"]["full"]["net_correct"]==74 and web["metrics"]["full"]["net_wrong"]==2,
            "P185, P200 veya P225 kaydı")
    return evidence,dict(p185_a1=h["a1"],p185_a3=h["a3"],p200=c,p225=web["metrics"]["full"],
                         p21_full_examples=manifest["natural_examples"],p21_full_weights=manifest["weights_sha256"])


def design():
    result=read(SOURCE/"result.json")
    review=read(PREV/"kosu_incelemesi.json")
    arms={k:read(SOURCE/k/"manifest.json") for k in ("A","B")}
    require(result["arms"]==arms==review["arms"] and arms["A"]["model_id"]!=arms["B"]["model_id"]
            and arms["A"]["extra_columns"]==0 and arms["B"]["extra_columns"]==20672,"Model kimlikleri")
    changes={v["adres"]:v for v in table(PREV/"degisen_21.tsv")}
    held={v["address"]:v for v in table(SOURCE/"kontrol_100.tsv")}
    rows=list(prior())
    keys={v["address"] for v in rows}
    changed=[v for v in rows if v["A"]!=v["B"]]
    focus=[v for v in rows if v["distinct"]=="1"]
    require(len(keys)==len(rows)==20927 and {v["address"] for v in changed}==changes.keys()
            and len(changes)==len(changed)==21 and len(focus)==307 and
            {v["address"] for v in rows if v["old_change"] in ("lost","gain")}==held.keys()
            and len(held)==100,"P543 konumları")
    require(all(v["family"] in FAMILIES and v["aligned"]=="1" for v in focus)
            and all(bool(v["family"])==(v["distinct"]=="1") for v in rows),"İşaret kapsamı")
    require(Counter(v["transition"] for v in changed)=={"gain":9,"lost":12} and
            {v["raw"] for v in changed if v["family"]}=={"Düzce","ahmakça","geldiğince"} and
            sum(bool(v["family"]) for v in changed)==3,"Değişen yollar")
    counts={k:dict(n=sum(v["role"]==k for v in rows),
                   focus=sum(v["role"]==k for v in focus),
                   changes=sum(v["role"]==k for v in changed)) for k in ROLES}
    require([(c["n"],c["focus"],c["changes"]) for c in counts.values()]==
            [(7053,105,6),(6754,120,7),(7120,82,8)],"Rol dağılımı")
    return dict(phase="P544",run=SOURCE.name,primary="assessment",roles=counts,controls=100,
            focus=307,changes=21,overlap=3,outside_focus=20620,total=20927,
            family_counts=dict(Counter(v["family"] for v in focus)),shared_columns=1048576,extra_columns=20672,
            scorer_ids={k:v["model_id"] for k,v in arms.items()},a1_contract_id=A1,
            comparisons={"A":"P543 A","C":"B ortak sütunlar","B":"P543 B",
                         "D":"A ortak sütunlar + B ek sütunlar"},
            training=False,gate_training=False,calibration=False,production=False,independent=False,selected=None)


def build():
    require(not (HERE/"runs").exists(),"Mevcut koşu")
    src=sources()
    history,reference=historical()
    plan=design()
    save(HERE/"plan.json",plan)
    for f in HERE.glob("*.py"):
        compile(f.read_text(encoding="utf8"),str(f),"exec")
    tree=ast.parse((HERE/"kontrol.py").read_text(encoding="utf8"))
    checks=[v.args[0].value for v in ast.walk(tree) if isinstance(v,ast.Call) and
            isinstance(v.func,ast.Name) and v.func.id=="check"]
    require(checks and len(checks)==len(set(checks)),"Sınama adları")
    package={rel(p):digest(p) for p in [*(HERE/k for k in FILES),ROOT/"DEVAM-NOKTASI-P544.md"]}
    save(HERE/"preparation.json",dict(phase="P544",a1_contract_id=A1,source_run=SOURCE.name,sources=src,
         history=history,reference=reference,package=package,checks=len(checks),training_applied=False,
         calibration_applied=False,experiment_started=False,production_changed=False,sealed_test_used=False))
    save(HERE/"status.json",dict(phase="P544",state="READY",preparation=digest(HERE/"preparation.json"),
         experiment_started=False,run=None,training_applied=False,message="Kayıtlı A3 ağırlıklarının analizi hazır."))
    print(len(src),len(package),len(checks),plan["roles"],plan["family_counts"])


if __name__=="__main__":
    build()
