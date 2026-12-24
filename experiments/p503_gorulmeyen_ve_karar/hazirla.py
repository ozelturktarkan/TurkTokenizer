"""P503 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p503_gorulmeyen_ve_karar.dosya import save


PREV = HERE.parent / "p502_ortak_isaret_maliyeti"
RUN = PREV / "runs/20261220T232853451625Z"
PIN = "622cf8c3c565efe67ec38ea941327d159c8a60e5cbb86f25a895b67112b8a897"
P436 = HERE.parent / "p436_gorulmeyen_bicimler"
ARCH = P436 / "runs/20261218T024728931980Z"
P501_TRACE = ROOT / "experiments/p501_isaret_erisimi/runs/20261220T230533412489Z/izler.jsonl"
REF = ROOT / "results_architecture_p21/inner-frequencies.json"
SPLIT = "P503 · P436 iç geliştirme ve P502 · görülmeyen biçimler ve karar"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P502" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 38
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P502 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P502 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,P436/"preparation.json",P436/"desen_kesisimi.json",ARCH/"result.json",
              ARCH/"bicimler.jsonl.gz",ARCH/"bolumler.json",ARCH/"receipt.json",P501_TRACE,
              RUN/"izler.jsonl.gz",RUN/"result.json",RUN/"kontroller.json",PREV/"hedefler.json"):
        require(rel(f) in sources,rel(f))
    legacy = read(P436/"preparation.json")
    pin(REF,legacy["sources"][rel(REF)])
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    before=read(ARCH/"result.json")
    groups=before["groups"]
    past=read(RUN/"result.json")
    controls=read(RUN/"kontroller.json")["rows"]
    narrow=read(P436/"desen_kesisimi.json")
    require(before["phase"]=="P436" and narrow["run"]==ARCH.name and
            groups["all"]["n"]==32385 and groups["new"]["valid"]==5733 and len(controls)==78,"Kapsam")
    return dict(phase="P503",previous_run=RUN.name,archive=ARCH.name,
        excluded=[v["position"] for v in controls if v["group"] in ("yazim","aday_eksigi")],
        modes=[r["mode"] for r in past["rows"]],applied=False,
        expected=dict(sentences=past["totals"]["sentences"],positions=groups["all"]["n"],
                      valid=groups["all"]["valid"],new=groups["new"]["n"],fresh=groups["new"]["valid"],
                      narrow=narrow["groups"]["positive_pattern"]["n"],controls=len(controls)))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P503.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels),excluded=len(notes["excluded"]),modes=len(notes["modes"]))
    manifest = dict(phase="P503", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P503", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P503 hazır. BASLAT.cmd ile başlatılır."))
    print("P503", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
