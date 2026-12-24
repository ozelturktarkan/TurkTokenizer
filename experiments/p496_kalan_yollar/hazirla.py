"""P496 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel,
)
from experiments.p496_kalan_yollar.dosya import save

from experiments.p494_ken_son_etiket.hazirla import RUN as PANEL, RAW

from experiments.p495_var_kok_turu.hazirla import RUN as QUESTIONS
WITNESSES = ROOT / "experiments/p483_kok_taniklari/runs/20261220T185124738213Z/izler.jsonl"
PREV = HERE.parent / "p495_var_kok_turu"
RUN = PREV / "runs/20261220T215017393748Z"
PIN = "69f8d6d48ce2d08dbcdae181ea55a884f8019c8733ec4056181cd44b8c278938"
SPLIT = "P496 · Kök, iyelik, çatı ve adlaşma · TRAIN"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P495" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 31
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P495 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P495 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, RUN/"izler.jsonl", RUN/"result.json", PREV/"hedefler.json",
              PREV/"kalan_12.tsv", PREV/"fiil_baglamlari.tsv", QUESTIONS/"result.json",
              QUESTIONS/"izler.jsonl", PANEL/"birimler.jsonl", WITNESSES, ROOT/"YOL-HARITASI-P494.md",
              RAW, ROOT/"morphology_p21.py", P416/"kontrol_yazim.json", P416/"kontrol_aday_eksigi.json"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    results=read(RUN/"result.json")
    t=results["totals"]["adj"]
    require((t["addresses"]["one"],t["addresses"]["multi"],t["main"]["source"],
             t["main"]["lost"],t["traces"]["proposed"])==(281,12,52,0,346),"P495 sıfat görünümü")
    multi={}
    for r in lines(RUN/"izler.jsonl"):
        paths=r["modes"]["adj"]
        if len(paths)>1:
            multi.setdefault(r["position"],[]).append(r["package"])
    targets={r["position"] for r in results["rows"]}
    questions=read(QUESTIONS/"result.json")["rows"]
    require(len(multi)==12 and sum(map(len,multi.values()))==13 and len(targets)==60
            and not targets.intersection(multi) and len(questions)==389 and
            len(set(multi).intersection(r["position"] for r in questions))==11,"P495 denetimleri")
    excluded=read(PREV/"hedefler.json")["excluded"]
    require(len(set(excluded))==55 and not set(multi).intersection(excluded),"Ayrı kontroller")
    return dict(phase="P496",previous_run=RUN.name,targets=multi,excluded=excluded,applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P496.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(traces=6887,addresses=5966,questions=389,source_checks=122,paired=24,
               proposals=293,one=281,multi=12,main_traces=13,held=60,checks=len(labels))
    manifest = dict(phase="P496", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P496", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P496 hazır. BASLAT.cmd ile başlatılır."))
    print("P496", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
