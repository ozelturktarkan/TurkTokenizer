"""P515 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p515_iyelik_uzak_bag.dosya import save


PREV = HERE.parent / "p514_iyelik_train_aktarimi"
RUN = PREV / "runs/20261221T223605852768Z"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
CACHE = ROOT / "experiments/p508_train_lik_aktarimi/runs/20261221T195124814305Z/izler.jsonl.gz"
PIN = "1bf9a51d7aa65210f433484f7f8acabd30a479e1390fd70e2812899ebaada02f"
SPLIT = "P515 · TRAIN · ikinci tekil iyelik ve uzak bağ · 143 + 16.726, 140 ayrı kontrol"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P514" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 51
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P514 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P514 durumu")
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
    for f in (lock,TRAIN,CACHE,PREV/"bag.py",PREV/"izler.py",PREV/"kosu_incelemesi.json",
              PREV/"ikinci_tekil_143.tsv",PREV/"ana_disi_140.tsv",PREV/"hedefler.json",
              RUN/"izler.jsonl.gz",RUN/"kisiler.tsv",RUN/"girdiler.json",RUN/"kontroller.json",
              RUN/"result.json",RUN/"koruma_69.tsv",RUN/"karsilastirma_231.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    old=read(RUN/"result.json")["totals"]
    review=read(PREV/"kosu_incelemesi.json")
    require(review["totals"]==old and review["run"]==RUN.name and not review["labels_changed"],"P514")
    rows=table(RUN/"kisiler.tsv")
    trace={r["address"]:r for r in rows if r["source"]}
    first={a:r for a,r in trace.items() if r["support"]=="eş çift"}
    second={a for a,r in first.items() if r["reference"]=="POSS_2_SING"}
    third={a for a,r in first.items() if r["reference"]=="POSS_3_SING"}
    outside={a for a,r in trace.items() if a not in first and r["person"]}
    other={a for a in outside if trace[a]["selector"]=="match"}
    saved=table(PREV/"ikinci_tekil_143.tsv")
    require(len(rows)==len({r["address"] for r in rows})==19997 and
            len(trace)==old["traced"]==19252 and len(first)==old["main"]==16869 and
            len(second)==old["second"]==143 and len(third)==old["third"]==16726
            and second|third==first.keys(),"P514 kümeleri")
    require(len(saved)==len(second) and {r["adres"] for r in saved}==second and
            all((r["yazım"],r["kaynak_anahtarı"],r["P513"])==
                tuple(first[r["adres"]][k] for k in ("raw","gold","person")) for r in saved),"143 kaynak")
    require(len(outside)==140 and outside=={r["adres"] for r in table(PREV/"ana_disi_140.tsv")} and
            other==set(review["outside"]["protected"]) and len(other)==9,"Ayrı koruma")
    require({a for a in second if first[a]["person"]=="POSS_3_SING"}==set(review["second"]["previous_mismatches"])
            and {a for a in second if first[a]["person"]=="POSS_2_SING"}==set(review["second"]["matches_p14"])
            and sum(not first[a]["person"] for a in second)==126 and len(review["second"]["matches_p14"])==9
            and len(review["second"]["previous_mismatches"])==8,"İkinci tekil dağılımı")
    require(sum(first[a]["person"]=="POSS_3_SING" for a in third)==1775 and
            sum(r["selector"]=="match" for r in first.values())==1627 and
            sum(r["selector"]=="match" for r in trace.values())==1805,"Önceki kontroller")
    held=read(PREV/"hedefler.json")["samples"]
    require(len(held)==807 and not trace.keys() & held.keys(),"Eski adresler")
    return dict(phase="P515",previous_run=RUN.name,applied=False,
                expected=dict(traced=19252,main=143,risks=8,deferred=126,protected=9,
                              comparison=16726,previous_third=1775,outside=140,outside_protected=9,
                              original_matches=1805,paired_matches=1627,excluded=807))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P515.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P515", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P515", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P515 hazır. BASLAT.cmd ile başlatılır."))
    print("P515", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
