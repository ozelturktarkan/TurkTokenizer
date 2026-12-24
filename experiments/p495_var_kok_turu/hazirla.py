"""P495 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p495_var_kok_turu.dosya import save

from experiments.p494_ken_son_etiket.hazirla import RUN as PANEL, RAW, PARENT, DELTA

PREV = HERE.parent / "p494_ken_son_etiket"
RUN = PREV / "runs/20261220T213746504348Z"
PIN = "e50ac0a1a828cd2e03d39cb8d49e7b88d406719c4b274b9072039cd5d6084d85"
SPLIT = "P495 · Varlık yükleminde kök türü · TRAIN"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P494" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 42
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P494 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P494 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, RUN/"izler.jsonl", RUN/"result.json", PREV/"hedefler.json",
              PREV/"kalan_65.tsv", PREV/"dallar_62.tsv", PREV/"acik_6.tsv", PREV/"izler.py",
              PANEL/"result.json", PANEL/"birimler.jsonl", ROOT/"YOL-HARITASI-P494.md",
              RAW, PARENT, DELTA, ROOT/"morphology_p21.py", P416/"kontrol_yazim.json",
              P416/"kontrol_aday_eksigi.json"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    results=read(RUN/"result.json")
    t=results["totals"]["verb"]
    require((t["addresses"]["one"],t["addresses"]["multi"],t["all"]["source_lost"],
             t["all"]["support_lost"],t["traces"]["proposed"])==(228,65,0,0,346),"P494 karşılaştırması")
    pairs=read(PANEL/"result.json")["comparison"]
    targets=[{k:r[k] for k in ("position","raw","words","origin")} |
             dict(kind=r["final"]["kind"],paths=r["final"]["paths"]) for r in pairs["targets"]]
    questions=results["rows"]
    addresses={r["position"] for r in targets}
    require(len(targets)==len(addresses)==60 and Counter(r["kind"] for r in targets)==
            {"varlık":53,"hareket":2,"ertele":5} and len(questions)==389 and
            not addresses.intersection(r["position"] for r in questions),"Panel ayrımı")
    excluded=read(PREV/"hedefler.json")["excluded"]
    require(len(set(excluded))==55 and not addresses.intersection(excluded),"Ayrı kontroller")
    return dict(phase="P495",previous_run=RUN.name,targets=targets,excluded=excluded,applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P495.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(traces=6887,addresses=5966,questions=389,source_checks=122,paired=24,
               proposals=293,one=228,multi=65,exist=53,movement=2,pending=5,other_multi=12,
               hits=321,checks=len(labels),cache=read(PREV/"preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P495", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P495", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P495 hazır. BASLAT.cmd ile başlatılır."))
    print("P495", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
