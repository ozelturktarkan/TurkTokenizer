"""P502 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel,
)
from experiments.p502_ortak_isaret_maliyeti.dosya import save

from experiments.p424_train_kapsam.hazirla import TRAIN,PARENT,DELTA

PREV = HERE.parent / "p501_isaret_erisimi"
RUN = PREV / "runs/20261220T230533412489Z"
PIN = "f1faf65f5ba7a655bcfcf80e5b4580e16464c4068dcaf075841dae62dfcc3c06"
P417 = HERE.parent / "p417_baglam_isaretleri_archive"
P424 = HERE.parent / "p424_train_kapsam"
LEDGER = ROOT / "experiments/p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
OLD_A = ROOT / "experiments/p496_kalan_yollar/runs/20261220T220311156450Z/izler.jsonl"
OLD_B = ROOT / "experiments/p498_eylem_adi_ve_bas/runs/20261220T223009838113Z/result.json"
OPEN = ROOT / "experiments/p494_ken_son_etiket/acik_6.tsv"
RIVALS = ROOT / "experiments/p493_ortak_karar/runs/20261220T211656205848Z/rakipler.tsv"
MULTI = ROOT / "experiments/p496_kalan_yollar/kalan_10.tsv"
SPLIT = "P502 · TRAIN · 18 dal ve dört öneri koşulu"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md", "hedefler.json")


def pinned():
    sources = {}
    def pin(f, h):
        require(f.resolve().is_relative_to(ROOT) and digest(f) == h, rel(f))
        sources[rel(f)] = h
    note = PREV / "kosu_inceleme_makbuzu.json"
    pin(note, PIN)
    proof = read(note)
    pin(RUN / "receipt.json", proof["receipt_sha256"])
    pin(PREV / "preparation.json", proof["preparation_sha256"])
    prep, rc = read(PREV / "preparation.json"), read(RUN / "receipt.json")
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P501" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 40
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P501 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P501 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,BASE,TRAIN,PARENT,DELTA,LEDGER,OLD_A,OLD_B,OPEN,RIVALS,MULTI,
              P416/"ortak.py",P417/"dallar.json",P417/"gozlem.py",P424/"tarama.py",
              RUN/"izler.jsonl",RUN/"result.json",RUN/"girdiler.json",RUN/"p500_423.tsv",PREV/"hedefler.json"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    past=read(PREV/"hedefler.json")
    counts=read(RUN/"result.json")["totals"]
    flags=read(RUN/"girdiler.json")["flags"]
    branches=[v["id"] for v in read(P417/"dallar.json")["branches"] if set(v["requires"]).intersection(flags)]
    require(len(branches)==18 and len(flags)==12 and counts["mismatches"]==0
            and counts["compared"]==295907 and len(set(past["excluded"]))==55,"P501 envanteri")
    return dict(phase="P502",previous_run=RUN.name,excluded=past["excluded"],train=past["train"],
                flags=flags,branches=branches,modes=["yuzey","bicim","ortak","yol"],applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P502.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["train"],compared=295907,branches=18,modes=4,controls=78,links=423,
               checks=len(labels),excluded=55)
    manifest = dict(phase="P502", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P502", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P502 hazır. BASLAT.cmd ile başlatılır."))
    print("P502", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
