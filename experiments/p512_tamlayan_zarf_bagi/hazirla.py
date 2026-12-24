"""P512 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p512_tamlayan_zarf_bagi.dosya import save


PREV = HERE.parent / "p511_bulunma_iyelik"
RUN = PREV / "runs/20261221T210602884809Z"
BASE = HERE.parent / "p510_kok_siniri_cekim/runs/20261221T204941880735Z"
PIN = "0b0063ad3df20b40c8efdd6838143e0bba25929575896a5d76b3d800700db006"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
CACHE = ROOT / "experiments/p508_train_lik_aktarimi/runs/20261221T195124814305Z/izler.jsonl.gz"
SPLIT = "P512 · TRAIN · tamlayan, zarf ve fiilimsi · 46 + 185 konum, 69 doğru öneri"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
         "bag.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
         "hedefler.json","inceleme.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P511" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 61
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P511 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P511 durumu")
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
    for f in (lock,TRAIN,CACHE,PREV/"kisi.py",PREV/"izler.py",PREV/"olcum.py",
              PREV/"kosu_incelemesi.json",PREV/"bag_incelemesi_46.tsv",RUN/"izler.jsonl.gz",
              RUN/"kisi_231.tsv",RUN/"koruma_69.tsv",RUN/"girdiler.json",RUN/"kontroller.json",
              RUN/"result.json",BASE/"konumlar_807.tsv",BASE/"girdiler.json",BASE/"izler.jsonl.gz"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def cohorts():
    rows=table(PREV/"bag_incelemesi_46.tsv")
    rival={r["adres"] for r in rows if r["tamlayanda_kişi_rakibi"]=="True"}
    adv={r["adres"] for r in rows if r["zarf_bağlamı"]=="True"}
    require(len(rows)==len(rival|adv)==46 and len(rival)==37 and len(adv)==10
            and len(rival&adv)==1,"37 + 10 − 1")
    return rival,adv


def inputs():
    import json
    rows=table(BASE/"konumlar_807.tsv")
    by={r["address"]:r for r in rows}
    pairs=table(RUN/"kisi_231.tsv")
    prev={r["address"]:r for r in pairs}
    saved=table(RUN/"koruma_69.tsv")
    guards={r["address"] for r in saved}
    rival,adv=cohorts()
    main=rival|adv
    rest=set(prev)-main
    old=read(RUN/"kontroller.json")
    require(len(rows)==len(by)==807 and len({r["raw"] for r in rows})==538 and
            {a:r["choice"] for a,r in by.items() if r["choice"]}==old["original_choice"] and
            len(old["original_choice"])==89,"P510 seçimleri")
    require(len(pairs)==len(prev)==231 and set(prev)=={a for a,r in by.items() if r["cue"]!="kişi çifti yok"}
            and main<=prev.keys() and len(rest)==185 and
            rival=={a for a,r in prev.items() if r["rule"]=="tamlayanda kişi rakibi"} and
            adv=={a for a,r in prev.items() if r["raw"] in ("kendiliğinden","Kendiliğinden")},
            "P511 grupları")
    require(all(all(by[a][k]==r[k] for k in ("raw","choice","gold","original_keys","views","document"))
            for a,r in prev.items()),"P510 ve P511")
    require(all(prev[r["adres"]]["raw"]==r["yazım"] and prev[r["adres"]]["person"]==r["P511"]
                for r in table(PREV/"bag_incelemesi_46.tsv")),"P511 incelemesi")
    require(len(saved)==len(guards)==69 and guards=={a for a,r in by.items() if r["selector"]=="match"}
            and all(by[a]["choice"]==by[a]["gold"]==old["protected"][a] and
                    by[a]["choice"] in json.loads(by[a]["original_keys"]) for a in guards)
            and (len(main&guards),len(rest&guards),len(guards-set(prev)))==(6,19,44),"Koruma")
    require(sum(bool(r["person"]) for r in pairs)==21 and sum(bool(prev[a]["person"]) for a in main)==1
            and sum(r["status"]=="incele" for r in pairs)==10,"P511 ipuçları")
    note=read(HERE/"inceleme.json")
    require(note["phase"]=="P512" and note["agent_draft"] and not note["applied"]
            and set(note["notes"])==main,"Ajan notları")
    return dict(phase="P512",previous_run=RUN.name,applied=False,
                samples={a:r["raw"] for a,r in by.items()},
                expected=dict(positions=807,forms=538,choices=89,pairs=231,rival=37,adverb=10,
                              overlap=1,main=46,comparison=185,correct=69,inside=25,outside=44,previous=21))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P512.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P512", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P512", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P512 hazır. BASLAT.cmd ile başlatılır."))
    print("P512", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
