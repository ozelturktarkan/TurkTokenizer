"""P500 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p500_cogul_tamlayan_okumalari.dosya import save

from experiments.p499_tamlayan_ve_sayi.hazirla import EDGES

PREV = HERE.parent / "p499_tamlayan_ve_sayi"
RUN = PREV / "runs/20261220T224326227597Z"
PIN = "4ffd5049d21bc4b860ce3d425842621b546c142d38f386916cf3c170c90d0dcb"
SPLIT = "P500 · Çoğul tamlayan, eylem adı, zamir ve yan cümle · TRAIN ve önceki kontroller"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P499" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 41
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P499 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P499 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock,BASE,EDGES,RUN/"izler.jsonl",RUN/"baglar.jsonl",RUN/"result.json",RUN/"kontroller.json",
              P416/"ortak.py",PREV/"hedefler.json",PREV/"izler.py",PREV/"ayrisma_36.tsv",PREV/"daralma_5.tsv"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    past=read(PREV/"hedefler.json")
    links=list(lines(RUN/"baglar.jsonl"))
    keys={tuple(v["positions"]) for v in links}
    group=[v for v in links if v["detail"]]
    require(len(keys)==len(links)==3532 and len(group)==423 and sum(len(v["pairs"]) for v in group)==1252
            and len(set(past["excluded"]))==55 and len(past["numbers"]+past["persons"])==13,"P499 envanteri")
    return dict(phase="P500",previous_run=RUN.name,excluded=past["excluded"],numbers=past["numbers"],
                persons=past["persons"],modes=["once","eylem","zamir","ortak"],applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(links=3532,focus=423,other=3109,prior_pairs=1252,plural_pairs=1206,controls=13,
               checks=len(labels),modes=4,excluded=55)
    manifest = dict(phase="P500", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P500", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P500 hazır. BASLAT.cmd ile başlatılır."))
    print("P500", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
