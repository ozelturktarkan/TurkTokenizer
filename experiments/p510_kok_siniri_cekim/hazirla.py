"""P510 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p510_kok_siniri_cekim.dosya import save


PREV = HERE.parent / "p509_tdk_ad_denetimi"
RUN = PREV / "runs/20261221T201600768479Z"
PIN = "b1d5d9234922221b99d7334ee0e7bd6ef53f5a397576dc6f33ca8cd58e0f8081"
REGISTRY = ROOT / "registry/s05-v0.3.1.json"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
CACHE = ROOT / "experiments/p508_train_lik_aktarimi/runs/20261221T195124814305Z/izler.jsonl.gz"
SPLIT = "P510 · TRAIN iç geliştirme · kök sınırı ve çekim · 807 konum"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
         "kisi.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P509" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 40
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P509 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P509 durumu")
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
    for f in (lock,REGISTRY,TRAIN,CACHE,PREV/"kosu_incelemesi.json",PREV/"kisi_incelemesi_6.tsv",
              RUN/"izler.jsonl.gz",RUN/"konumlar_807.tsv",RUN/"ek_izleri.tsv",RUN/"dogru_69.tsv",
              RUN/"hedef_90.tsv",RUN/"kontrol_717.tsv",RUN/"tdk.json",RUN/"result.json",
              HERE.parent/"p507_lik_yumusamasi/bag.py",HERE.parent/"p506_kok_turetme_siniri/bag.py"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    import json
    rows=table(RUN/"konumlar_807.tsv")
    original={r["address"]:r for r in rows}
    targets=table(RUN/"hedef_90.tsv")
    guards=table(RUN/"dogru_69.tsv")
    controls=table(RUN/"kontrol_717.tsv")
    require(len(original)==len(rows)==807 and len({r["raw"] for r in rows})==538
            and len({r["document"] for r in rows})==201 and len({r["word"] for r in rows})==318,"Grup")
    require(targets==[r for r in rows if r["group"]=="hedef"] and len(targets)==90 and
            controls==[r for r in rows if r["group"]=="kontrol"] and len(controls)==717 and
            guards==[r for r in controls if r["selector"]=="match"] and len(guards)==69 and
            all(r["gold"]==r["choice"] and r["choice"] in json.loads(r["original_keys"]) for r in guards),
            "P509 seçimleri")
    require(sum(r["from_gold"]=="True" for r in controls)==630 and
            sum(r["mixed"]=="True" for r in targets)==57 and sum(bool(r["choice"]) for r in rows)==89,
            "P509 karşılaştırma kümeleri")
    require(len(table(RUN/"ek_izleri.tsv"))==1363 and not read(RUN/"tdk.json")["pending"],"Kapalı izler")
    notes=read(HERE/"inceleme.json")
    focus={r["adres"]:r["yazım"] for r in table(PREV/"kisi_incelemesi_6.tsv")}
    require(notes["agent_draft"] and not notes["applied"] and set(notes["notes"])==set(focus)
            and len(focus)==6 and list(focus.values()).count("başkanlığında")==5
            and list(focus.values()).count("uzaklığında")==1 and
            all(original[a]["raw"]==w and original[a]["mixed"]=="True" for a,w in focus.items()),"Altı kayıt")
    return dict(phase="P510",previous_run=RUN.name,applied=False,
                samples={a:v["raw"] for a,v in original.items()},
                expected=dict(positions=807,forms=538,documents=201,words=318,traces=1363,keys=2377,
                              targets=90,controls=717,direct=630,multiple=57,choices=89,correct=69,focus=6))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P510.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P510", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P510", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P510 hazır. BASLAT.cmd ile başlatılır."))
    print("P510", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
