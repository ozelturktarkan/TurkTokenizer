"""P518 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, read, require, digest, rel,
)
from experiments.p518_iyelik_zarf_ayrimi.dosya import save


PREV = HERE.parent / "p517_tamlayan_tek_yol"
RUN = PREV / "runs/20261221T232548213188Z"
BASE = ROOT / "experiments/p514_iyelik_train_aktarimi/runs/20261221T223605852768Z"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
CACHE = ROOT / "experiments/p508_train_lik_aktarimi/runs/20261221T195124814305Z/izler.jsonl.gz"
PIN = "1de6fa89611d75c6507f9b8d8bf623454bb85e0ff4acffc17ce8579d5f70b04e"
SPLIT = "P518 · TRAIN · iyelikli ad ve zarf · 2.339 konum, 1.834 koruma"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
         "bag.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
         "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P517" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 59
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P517 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P517 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("upstream/base/data/lexicon-combined.dict","data/s04/lexicon-additions.dict",
                 "data/s06e-r5/lexical-readings.json","registry/s05-v0.3.1.json","surface_search_p9.py","projection_p11.py","projection_paths_p21.py","morphology_p11.py",
                 "typed_candidates_p21.py","surface_candidates_p21.py","upstream/base/src/r5/lexicon.py",
                 "pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,TRAIN,CACHE,PREV/"kosu_incelemesi.json",PREV/"zarf_adayi_2339.tsv",
              PREV/"KOSU-INCELEMESI.md",RUN/"izler.jsonl.gz",RUN/"girdiler.json",RUN/"koruma_1786.tsv",
              RUN/"ana_1059.tsv",RUN/"kontroller.json",RUN/"result.json",BASE/"kisiler.tsv",
              BASE/"girdiler.json",BASE.parents[1]/"hedefler.json"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    require(review["totals"]==read(RUN/"result.json")["totals"] and review["run"]==RUN.name and
            not review["labels_changed"],"P517 sonuçları")
    panel=table(PREV/"zarf_adayi_2339.tsv")
    data={r["address"]:r for r in table(BASE/"kisiler.tsv") if r["source"]}
    old=table(RUN/"koruma_1786.tsv")+[r for r in table(RUN/"ana_1059.tsv") if r["signal"]]
    kept={r["address"] for r in old}
    wins={r["adres"] for r in panel if r["durum"]=="iyelik uyumu"}
    risks={r["adres"] for r in panel if r["durum"]=="zarfla çatışma"}
    require(len(panel)==len({r["adres"] for r in panel})==2339 and len(risks)==22 and len(wins)==112
            and len(kept)==len(old)==1834 and kept & {r["adres"] for r in panel}==wins,"Koruma")
    require(all(r["person"]==data[r["address"]]["reference"] and r["support"]=="eş çift" for r in old)
            and all((r["yazım"],r["belge"],r["kaynak_anahtarı"],r["eski_seçim"])==
                    tuple(data[r["adres"]][k] for k in ("raw","document","gold","choice")) for r in panel),
            "P517 başvuruları")
    require(len(data)==19252 and len({r["yazım"] for r in panel})==61 and
            len({r["küçük_harf"] for r in panel})==39 and len({r["belge"] for r in panel})==256 and
            sum(not r["kişi_önerisi"] for r in panel)==2205 and sum(not r["süzgeç_dışı"] for r in panel)==2216
            and len(read(BASE.parents[1]/"hedefler.json")["samples"])==807,"İz kapsamı")
    return dict(phase="P518",previous_run=RUN.name,applied=False,
        expected=dict(traced=19252,paired=16869,main=2339,clean=2216,forms=39,writings=61,documents=256,
                      noun=1853,adverb=449,other=37,risks=22,wins=112,pending=2205,protected=1834,
                      matched=1805,main_matched=257,risk_matched=5,mixed=204,excluded=807))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P518.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P518", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P518", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P518 hazır. BASLAT.cmd ile başlatılır."))
    print("P518", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
