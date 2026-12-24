"""P501 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p501_isaret_erisimi.dosya import save

from experiments.p424_train_kapsam.hazirla import TRAIN,PARENT,DELTA

PREV = HERE.parent / "p500_cogul_tamlayan_okumalari"
RUN = PREV / "runs/20261220T225256315757Z"
PIN = "283591676a60601df7ee447051c9541bbc77dfa2347d088447b26dd538080d51"
P417 = HERE.parent / "p417_baglam_isaretleri_archive"
P424 = HERE.parent / "p424_train_kapsam"
SPLIT = "P501 · P15 TRAIN · Etiketsiz işaret erişimi"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P500" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 40
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P500 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P500 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,BASE,TRAIN,PARENT,DELTA,P424/"preparation.json",P424/"tarama.py",P424/"hazirla.py",
              P417/"dallar.json",P417/"isaretler.json",P417/"gozlem.py",P417/"summary.json",
              ROOT/"a23/runtime.py",RUN/"result.json",PREV/"hedefler.json",PREV/"etki_16.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    inventory=read(P424/"preparation.json")["inventory"]
    items=read(P417/"isaretler.json")["features"]
    branches=read(P417/"dallar.json")["branches"]
    groups=read(P417/"summary.json")["controls"]
    excluded=groups["spelling"]+groups["no_native_path"]
    require(len(items)==len({r["feature"]for r in items})==98 and len(branches)==62
            and sum(len(r["requires"])for r in branches)==131 and len(set(excluded))==55
            and set(excluded)==set(read(PREV/"hedefler.json")["excluded"]),"P417 envanteri")
    require((inventory["sentences"],inventory["tokens"])==(27512,364498),"TRAIN")
    return dict(phase="P501",previous_run=RUN.name,excluded=excluded,
                train={k:inventory[k] for k in ("sentences","tokens","parent","delta")},
                applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P501.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["train"],features=98,branches=62,uses=131,measurable=12,
               checks=len(labels),excluded=55,links=423)
    manifest = dict(phase="P501", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P501", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P501 hazır. BASLAT.cmd ile başlatılır."))
    print("P501", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
