"""P504 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p504_tdk_on_sozluk_istem.dosya import save


from experiments.p424_train_kapsam.hazirla import TRAIN,PARENT,DELTA

PREV = HERE.parent / "p503_gorulmeyen_ve_karar"
RUN = PREV / "runs/20261220T234405008211Z"
PIN = "00833f571777f478858f2e4c0e0b1f6738d9165ba24760514a7cdafb82b0e2df"
S04 = ROOT / "data/s04/tdk-headword-evidence.json"
NOTE = ROOT / "TDK-GELISMIS-ARAMA-NOTU.md"
P501_TRACE = ROOT / "experiments/p501_isaret_erisimi/runs/20261220T230533412489Z/izler.jsonl"
P502_CTR = ROOT / "experiments/p502_ortak_isaret_maliyeti/runs/20261220T232853451625Z/kontroller.json"
LEDGER = ROOT / "experiments/p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
SPLIT = "P504 · İç geliştirme ön sözlük denetimi ve TRAIN fiil istemleri"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md", "hedefler.json","tdk.json","sozluk.py")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P503" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 34
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P503 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P503 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    pin(S04,"8821ecfa5b1913646b6db3419070bacb598aaecf496ad4f00a7d982fac190736")
    pin(NOTE,"1a1fe85d3929b4e66733ecf4d33548dbc8dae8c2f2c1225d06d35601d01d3d98")
    for f in (lock,TRAIN,PARENT,DELTA,LEDGER,P501_TRACE,P502_CTR,
              RUN/"izler.jsonl.gz",RUN/"result.json",RUN/"kontroller.json",PREV/"hedefler.json",
              HERE.parent/"p424_train_kapsam/tarama.py",HERE.parent/"p501_isaret_erisimi/bag.py"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    old = read(RUN/"result.json")
    ctrl = read(P502_CTR)["rows"]
    excluded = sorted(v["position"] for v in ctrl)
    local = read(HERE/"tdk.json")
    v = local["verbs"]
    labels = local["entries"]
    legacy = read(S04)["entries"]
    totals = old["totals"]
    require(len(legacy)==83 and all(r["status"]=="OK" for r in legacy),"S04")
    require(len({x["query"] for x in labels})==len(labels)==14,"Madde kanıtı")
    require(len({x["stem"] for x in v})==len(v)==15 and len({x["id"] for x in v})==15,"Fiil örnekleri")
    for r in v:
        require(r["senses"] and r["lemma"] in (r["stem"]+"mak",r["stem"]+"mek")
                and all(1<=int(i)<=r["n"] and tags and set(tags)<={"-e","-de","-den","-i","-le","nesnesiz"}
                        for i,tags in r["senses"].items()),r["lemma"])
    require(len(set(excluded))==len(ctrl)==78 and len(read(RUN/"kontroller.json")["excluded"])==55
            and totals["positions"]==32385 and totals["fresh"]==5733,"P503")
    return dict(phase="P504",previous_run=RUN.name,excluded=excluded,applied=False,
        train=dict(parent=66417,delta=6061,sentences=27512,tokens=364498),
        expected=dict(positions=32385,fresh=5733,missing=430,other_pos=205,typed=132,main=635,
                      roots=423,pairs=431,documents=48,controls=78,verbs=len(v),entries=len(labels),s04=len(legacy)))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P504.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],**notes["train"],checks=len(labels))
    manifest = dict(phase="P504", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P504", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P504 hazır. BASLAT.cmd ile başlatılır."))
    print("P504", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
