"""P498 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p498_eylem_adi_ve_bas.dosya import save

from experiments.p497_ortak_dal_denetimi.hazirla import SOURCES, RUN as PANEL

PREV = HERE.parent / "p497_ortak_dal_denetimi"
RUN = PREV / "runs/20261220T221748978783Z"
PIN = "2cf56bf2b3992594c3342d28d5326523e7a631eb06447d991d623fed62fa7100"
SPLIT = "P498 · K08.2 ve K03.3 · TRAIN ve ayrı CALIB kontrolü"
REFERENCE = SOURCES[465].parents[1] / "hedefler.json"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P497" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 35
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P497 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P497 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, RUN/"izler.jsonl", RUN/"result.json", RUN/"baglar.jsonl", PREV/"hedefler.json",
              PREV/"uc_uyari.tsv", PREV/"olcum.py", PREV/"bag.py", PANEL/"izler.jsonl", PANEL/"result.json",
              P416/"ortak.py", P416/"kurallar.json", REFERENCE, SOURCES[453]/"izler.jsonl", SOURCES[465]/"izler.jsonl"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    goal=read(PREV/"hedefler.json")
    rows=list(lines(RUN/"izler.jsonl"))
    focus=goal["anchors"]["465"]
    k08=[v for v in rows if "K08.2" in v["branches"]]
    require(len(rows)==393 and len(k08)==15 and len({v["position"]for v in k08})==14
            and len(focus)==5 and {v["position"]for v in rows if v["package"]==465}==set(focus)
            and len(goal["branches"])==26 and len(set(goal["excluded"]))==55,"P497 envanteri")
    return dict(goal,phase="P498",previous_run=RUN.name,focus=focus)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P498.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(traces=393,addresses=356,train=348,calib=8,k08_traces=15,k08_positions=14,
               focus=5,held=76,old_branches=26,old_anchors=310,links=3532,checks=len(labels))
    manifest = dict(phase="P498", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P498", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P498 hazır. BASLAT.cmd ile başlatılır."))
    print("P498", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
