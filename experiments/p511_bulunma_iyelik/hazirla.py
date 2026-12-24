"""P511 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p511_bulunma_iyelik.dosya import save


PREV = HERE.parent / "p510_kok_siniri_cekim"
RUN = PREV / "runs/20261221T204941880735Z"
PIN = "fb7c038269d3d042d9398abc3cb36a74006ae20e83482a3bbb99885409131e32"
REGISTRY = ROOT / "registry/s05-v0.3.1.json"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
CACHE = ROOT / "experiments/p508_train_lik_aktarimi/runs/20261221T195124814305Z/izler.jsonl.gz"
SPLIT = "P511 · TRAIN · bulunma ve iyelik · 19 + 212 konum, 69 doğru öneri"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P510" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 51
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P510 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P510 durumu")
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
    for f in (lock,TRAIN,CACHE,PREV/"bag.py",PREV/"kisi.py",PREV/"kosu_incelemesi.json",
              PREV/"kisi_ciftleri_231.tsv",PREV/"bulunma_19.tsv",PREV/"kisi_onerileri_14.tsv",
              RUN/"izler.jsonl.gz",RUN/"konumlar_807.tsv",RUN/"koruma_69.tsv",RUN/"girdiler.json",
              RUN/"secimler_89.tsv",RUN/"kontroller.json",RUN/"result.json"):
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
    by={r["address"]:r for r in rows}
    pairs=table(PREV/"kisi_ciftleri_231.tsv")
    main=table(PREV/"bulunma_19.tsv")
    saved=table(RUN/"koruma_69.tsv")
    all_pairs={r["adres"] for r in pairs}
    loc={r["adres"] for r in main}
    rest=all_pairs-loc
    guards={r["address"] for r in saved}
    require(len(rows)==len(by)==807 and len(by)==len({r["address"] for r in rows}) and
            sum(bool(r["choice"]) for r in rows)==89,"P510")
    require(len(pairs)==len(all_pairs)==231 and len(main)==len(loc)==19 and len(rest)==212
            and loc=={r["adres"] for r in pairs if r["bulunma"]=="True"}
            and all_pairs=={a for a,r in by.items() if r["cue"]!="kişi çifti yok"},"Kişi çiftleri")
    require(all(by[r["adres"]]["raw"]==r["yazım"] and by[r["adres"]]["gold"]==r["kaynak_anahtarı"]
                and by[r["adres"]]["choice"]==r["seçim_anahtarı"] for r in pairs),"Adres eşlemesi")
    require(len(saved)==len(guards)==69 and guards=={a for a,r in by.items() if r["selector"]=="match"}
            and all(by[a]["choice"]==by[a]["gold"] and by[a]["choice"] in json.loads(by[a]["original_keys"])
                    for a in guards) and (len(loc&guards),len(rest&guards),len(guards-all_pairs))==(2,23,44),
            "Koruma kesişimi")
    note=read(HERE/"inceleme.json")
    require(note["agent_draft"] and not note["applied"] and set(note["notes"])==loc,"İnceleme kapsamı")
    require({r["adres"] for r in table(PREV/"kisi_onerileri_14.tsv")}=={a for a,r in by.items() if r["suggest"]}
            and sum(bool(r["suggest"]) for r in rows)==14,"P510 önerileri")
    return dict(phase="P511",previous_run=RUN.name,applied=False,
                samples={a:r["raw"] for a,r in by.items()},
                expected=dict(positions=807,forms=538,choices=89,pairs=231,locative=19,comparison=212,
                              correct=69,inside=25,outside=44,previous=14))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P511.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P511", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P511", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P511 hazır. BASLAT.cmd ile başlatılır."))
    print("P511", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
