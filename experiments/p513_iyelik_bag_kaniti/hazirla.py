"""P513 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p513_iyelik_bag_kaniti.dosya import save


PREV = HERE.parent / "p512_tamlayan_zarf_bagi"
RUN = PREV / "runs/20261221T215019654806Z"
BASE = HERE.parent / "p510_kok_siniri_cekim/runs/20261221T204941880735Z"
PAIR = HERE.parent / "p511_bulunma_iyelik/runs/20261221T210602884809Z"
PIN = "45231b84cf6dfb26537b632487c77af774a5febadc5825263e01eeb6152d09e0"
SPLIT = "P513 · TRAIN · iyelik için ek bağlam · 18 + 213 konum, 69 doğru öneri"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P512" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 58
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P512 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P512 durumu")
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
    for f in (lock,PREV/"bag.py",PREV/"kosu_incelemesi.json",PREV/"bag_farklari_18.tsv",
              RUN/"izler.jsonl.gz",RUN/"kisi_231.tsv",RUN/"koruma_69.tsv",RUN/"girdiler.json",
              RUN/"kontroller.json",RUN/"result.json",BASE/"konumlar_807.tsv",BASE/"girdiler.json",
              PAIR/"girdiler.json",PAIR.parents[1]/"olcum.py",PAIR.parents[1]/"izler.py"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def cohorts():
    panel=table(PREV/"bag_farklari_18.tsv")
    def addresses(*labels):
        return {r["adres"] for r in panel if r["inceleme"] in labels}
    pending=addresses("yakınlık uyumu ertelendi")
    controls=addresses("zarf veya ilgeç","zamir ve öbek sınırı")
    paths=addresses("ayrı türetme yolu")
    require([len(x) for x in (pending,controls,paths,pending|controls|paths,panel)]==
            [12,4,2,18,18],"P512 inceleme grupları")
    return pending,controls,paths


def inputs():
    import json
    base=table(BASE/"konumlar_807.tsv")
    by={r["address"]:r for r in base}
    pairs=table(RUN/"kisi_231.tsv")
    prev={r["address"]:r for r in pairs}
    saved=table(RUN/"koruma_69.tsv")
    guards={r["address"] for r in saved}
    pending,controls,paths=cohorts()
    main=pending|controls|paths
    rest=set(prev)-main
    old=read(RUN/"kontroller.json")
    require(len(base)==len(by)==807 and len({r["raw"] for r in base})==538 and
            {a:r["choice"] for a,r in by.items() if r["choice"]}==old["original_choice"] and
            len(old["original_choice"])==89,"P510 seçimleri")
    require(len(pairs)==len(prev)==231 and set(prev)=={a for a,r in by.items() if r["cue"]!="kişi çifti yok"}
            and main<=prev.keys() and len(rest)==213 and
            pending|controls=={a for a,r in prev.items() if r["person"]!=r["proximity"]} and
            pending=={a for a,r in prev.items() if r["near_status"]=="uyum" and not r["person"]} and
            paths=={a for a,r in prev.items() if r["status"]=="dayanak yok"},"P512 grupları")
    require(all(all(by[a][k]==r[k] for k in ("raw","choice","gold","original_keys","views","document"))
            for a,r in prev.items()),"P510 ve P512")
    require(all(prev[r["adres"]]["raw"]==r["yazım"] and prev[r["adres"]]["person"]==r["P512"]
                and prev[r["adres"]]["gold"]==r["kaynak_anahtarı"]
                for r in table(PREV/"bag_farklari_18.tsv")),"P512 incelemesi")
    require(len(saved)==len(guards)==69 and guards=={a for a,r in by.items() if r["selector"]=="match"}
            and all(by[a]["choice"]==by[a]["gold"]==old["protected"][a] and
                    by[a]["choice"] in json.loads(by[a]["original_keys"]) for a in guards)
            and (len(main&guards),len(rest&guards),len(guards-set(prev)))==(4,21,44),"Koruma")
    require(sum(bool(r["person"]) for r in pairs)==63 and sum(bool(prev[a]["person"]) for a in main)==2
            and sum(prev[a]["status"]=="uyum" for a in rest)==51 and
            sum(prev[a]["status"]=="incele" for a in rest)==10,"P512 ipuçları")
    note=read(HERE/"inceleme.json")
    require(note["phase"]=="P513" and note["agent_draft"] and not note["applied"]
            and set(note["notes"])==main,"Ajan notları")
    return dict(phase="P513",previous_run=RUN.name,applied=False,
                samples={a:r["raw"] for a,r in by.items()},
                expected=dict(positions=807,forms=538,choices=89,pairs=231,pending=12,controls=4,paths=2,
                              main=18,comparison=213,correct=69,inside=25,outside=44,previous=63))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P513.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P513", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P513", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P513 hazır. BASLAT.cmd ile başlatılır."))
    print("P513", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
