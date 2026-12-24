"""P602 sürüm planı. P601 çalışma dosyaları ile ölçüm girdilerini ayrı tut."""
from datetime import datetime, timezone
from pathlib import Path
import sys
import sysconfig
from experiments.p543_kontrollu_a3.dosya import digest, read, require

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SHARED = HERE.parent / "p572_bagimsiz_paket"
OLD = HERE.parent / "p601_canli_genis"
RUN = OLD / "runs/20261224T161924778211Z"
STAMP = "06ae9361de68d2c284de75b1881a5cca50af3b2e0969b19c376793b9d196a334"
P572_PLAN = "3f421a33ad59ea93af42ce50c7de75836e6a63153e1d98e16ca6e8b0a6e8d8ff"
P572_PREP = "84e32f67bad2cb3690670164f2c6a9b7b7eda7c25a58b9e9c13cbcc522dd1780"
LOCK = "releases/p21-stable/lock.json"
MOTOR = "experiments/p601_canli_genis/motor.json"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
NAME = "turktokenizer_p601"
VERSION = "0.2.0rc2"
RELEASE = "v0.2.0-rc.2"
TAG = "cp311-cp311-win_amd64"
DIST = f"{NAME}-{VERSION}"
WHEEL = f"{DIST}-{TAG}.whl"
ARCHIVE = f"TurkTokenizer-P601-{VERSION}-win64.zip"
FLAGS = dict(training_applied=False, calibration_applied=False, threshold_search=False,
             production_changed=False, labels_changed=False, sealed_test_used=False,
             independent_result=False, published=False, development_only=True)
GOALS = dict(sentences=2497, positions=28450, tokens=99675, gains=238, correct=22259,
             token=21680, remaining=150, blocks=27, history=489, same_ids=12,
             prior4=4, token_gains=222, original=22021, original_token=21458)
FILES = (ARCHIVE, ARCHIVE+".sha256", WHEEL, "paket.json", "kurulum.json", "karsilastirma.json",
         "konumlar.tsv.gz", "farklar.tsv", "sonuclar.json", "SONUC.md")
PACKAGE = ("__init__.py", "BASLAT.cmd", "README.md", "hazirla.py", "plan.json", "paket.py",
           "kiyas.py", "konum.py", "istemci.py", "run.py", "rapor.py", "dagitim/kur.py",
           "dagitim/KUR.cmd", "dagitim/README.md", "yukleyici/__init__.py", "yukleyici/__main__.py")


def now():
    return datetime.now(timezone.utc).isoformat()


def check(base, hashes):
    for key, value in hashes.items():
        path = (base/key).resolve()
        require(path.is_relative_to(base) and path.is_file() and digest(path)==value, key)


def reference():
    require(digest(OLD/"kosu_inceleme_makbuzu.json")==STAMP, "P601 inceleme kaydı")
    review = read(OLD/"kosu_inceleme_makbuzu.json")
    require(review["phase"]=="P601" and review["run"]==RUN.name and not review["rerun"]
            and digest(OLD/"preparation.json")==review["preparation_sha256"]
            and digest(RUN/"receipt.json")==review["receipt_sha256"], "P601 koşu kimliği")
    check(ROOT, review["outputs"])
    cfg = read(OLD/"preparation.json")
    check(OLD, cfg["package"])
    receipt = read(RUN/"receipt.json")
    require(receipt["phase"]=="P601" and receipt["preparation"]==review["preparation_sha256"]
            and receipt["passed"] and receipt["live_engine"] and not receipt["sealed_test_used"]
            and receipt["base"]=="P597/genis" and receipt["a1_contract_id"]==A1,
            "P601 motor ve veri sözleşmesi")
    check(RUN, receipt["outputs"])
    r = read(RUN/"sonuclar.json")
    require(r["passed"] and not r["errors"] and r["matched"]==r["positions"]==GOALS["positions"]
            and r["sentences"]==GOALS["sentences"] and r["counts"]["tokens"]==GOALS["tokens"]
            and all(r["sizes"][k]==n for k,n in GOALS.items() if k not in ("positions","sentences","tokens"))
            and r["counts"]["veto"]==0 and r["same_unaligned"]==2, "P601 karşılaştırma hedefleri")
    return receipt


def build_plan(receipt):
    # P572'nin doğrulanmış çekirdeği, yeni motorun sabit kaynakları ve tek yeni kimlik dosyası.
    require(digest(SHARED/"plan.json")==P572_PLAN and digest(SHARED/"preparation.json")==P572_PREP,
            "P572 kaynak listesi")
    parent = read(SHARED/"plan.json")
    old = parent["runtime"]
    motor = read(ROOT/MOTOR)
    require(motor["models"]==receipt["models"]==old["models"] and
            all(motor[k]==receipt[k] for k in ("phase","base","a1_contract_id","selector","gate")),
            "P601 seçici ve modeller")
    additions = motor["files"].keys()-old["files"].keys()
    require(len(additions)==109 and all(k.startswith("experiments/") and k.endswith(".py")
            and "/runs/" not in k for k in additions), "P601 ek kaynaklar")
    files = {**old["files"], **motor["files"], MOTOR:digest(ROOT/MOTOR)}
    lock = read(ROOT/LOCK)
    require(len(files)==358 and old["files"].items()<=files.items()
            and len(lock["files_sha256"])==166 and lock["files_sha256"].items()<=files.items()
            and lock["a1_contract_id"]==A1 and lock["vocabulary_size"]==345127
            and not (files.keys() & parent["external_inputs"].keys()), "P21 kilidi ve paket kapsamı")
    layers = dict(old["engine"], selector=motor["selector"], rule_gate=motor["gate"])
    runtime = dict(old, phase="P601", name=NAME, version=VERSION, release=RELEASE, engine=layers,
                   files=dict(sorted(files.items())))
    return dict(parent, runtime=runtime, source_run=RUN.name, review=STAMP, archive=ARCHIVE, wheel=WHEEL,
                code=sorted(set(parent["code"]) | additions), assets=sorted([*parent["assets"],MOTOR]),
                core_bytes=sum((ROOT/k).stat().st_size for k in files), goals=GOALS)


def verify(tag):
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11)
            and sysconfig.get_platform()=="win-amd64", "CPython 3.11 x64 Windows")
    require(tag==digest(HERE/"preparation.json"), "P602 hazırlık özeti")
    prep = read(HERE/"preparation.json")
    require(prep==dict(phase="P602",source_run=RUN.name,review=STAMP,runner="BASLAT.cmd",
                       release=RELEASE,archive=ARCHIVE,wheel=WHEEL,goals=GOALS,experiment_started=False,
                       package={k:digest(HERE/k) for k in PACKAGE},**FLAGS), "P602 paket kimliği")
    receipt = reference()
    plan = read(HERE/"plan.json")
    require(plan==build_plan(receipt), "P602 dağıtım planı")
    check(ROOT, plan["runtime"]["files"])
    check(ROOT, plan["external_inputs"])
    check(SHARED/"kaynak_wheels", plan["wheels"])
    notices = read(SHARED/"preparation.json")["package"]
    check(SHARED, {"bildirimler/"+k:notices["bildirimler/"+k] for k in plan["notices"]})
    return plan,receipt
