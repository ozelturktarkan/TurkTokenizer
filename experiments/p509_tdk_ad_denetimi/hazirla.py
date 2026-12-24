"""P509 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p509_tdk_ad_denetimi.dosya import save


PREV = HERE.parent / "p508_train_lik_aktarimi"
RUN = PREV / "runs/20261221T195124814305Z"
PIN = "6956345a9616fd973ac0ece4b613e8ecc8f44c0583af99d7324aa4fa1b8fed2d"
REGISTRY = ROOT / "registry/s05-v0.3.1.json"
SPLIT = "P509 · TRAIN iç geliştirme · TDK ad kanıtı · 90 hedef, 717 kontrol"
FILES = ("__init__.py","BASLAT.cmd","YEREL.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
         "sorgu.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P508" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 38
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P508 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P508 durumu")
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
    for f in (lock,REGISTRY,PREV/"bag.py",PREV/"kanit_318.tsv",PREV/"kosu_incelemesi.json",
              RUN/"izler.jsonl.gz",RUN/"konumlar.tsv",RUN/"girdiler.json",RUN/"kontroller.json",
              HERE.parent/"p507_lik_yumusamasi/bag.py",HERE.parent/"p505_tdk_toplu_denetim/tdk.py",
              HERE.parent/"p505_tdk_toplu_denetim/sorgu.py",ROOT/"data/s04/tdk-headword-evidence.json"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    from collections import Counter
    import json
    inventory=table(PREV/"kanit_318.tsv")
    queries=sorted(r["ad_önerisi"] for r in inventory)
    addresses={a:r["ad_önerisi"] for r in inventory for a in r["adresler"].split()}
    prior=set(read(RUN/"girdiler.json")["queries"])
    prior.update(r["query"].lower() for r in read(ROOT/"data/s04/tdk-headword-evidence.json")["entries"])
    require(len(queries)==len(set(queries))==318 and not prior.intersection(queries) and
            all(w.isalpha() and w==w.lower() and w.endswith(("lık","lik","luk","lük"))
                and len(w)<=50 for w in queries),"Ad önerileri")
    require(len(addresses)==sum(int(r["konum"]) for r in inventory)==807 and
            Counter(addresses.values())=={r["ad_önerisi"]:int(r["konum"]) for r in inventory},"Adresler")
    rows=[r for r in table(RUN/"konumlar.tsv") if r["scope"]=="ana" and r["uncovered"]=="True"]
    require(len(rows)==len(addresses) and {r["address"] for r in rows}==set(addresses)
            and all(json.loads(r["missing_lemmas"])==[addresses[r["address"]]] and r["soft"]=="True"
                    and r["supported"]=="False" and r["unqueried"]=="True" for r in rows),"P508")
    require(len({r["raw"] for r in rows})==538 and len({r["document"] for r in rows})==201,"Yazımlar")
    require(Counter(r["missing_shape"] for r in rows)=={"True":90,"False":717} and
            sum(r["selector"]=="match" for r in rows)==69 and
            all(r["selector"]!="match" or r["missing_shape"]=="False" and r["gold"]==r["choice"]
                for r in rows),"Koruma")
    return dict(phase="P509",previous_run=RUN.name,applied=False,queries=queries,
                forms=sorted({r["raw"] for r in rows}),
                expected=dict(positions=807,queries=318,forms=538,documents=201,traces=1363,keys=2377,
                              targets=90,target_words=17,controls=717,correct=69))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P509.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P509", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P509", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P509 hazır. BASLAT.cmd ile başlatılır."))
    print("P509", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
