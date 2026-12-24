"""P508 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p508_train_lik_aktarimi.dosya import save


from experiments.p424_train_kapsam.hazirla import PARENT,DELTA

PREV = HERE.parent / "p507_lik_yumusamasi"
RUN = PREV / "runs/20261221T192611202013Z"
PIN = "df2e21d631097618e09e74ea6bd48d747c0d62da7c65bf4612ba66ec847c3840"
REGISTRY = ROOT / "registry/s05-v0.3.1.json"
LEDGER = ROOT / "experiments/p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
NOVEL = ROOT / "experiments/p436_gorulmeyen_bicimler/runs/20261218T024728931980Z/bicimler.jsonl.gz"
CARDS = ROOT / "experiments/p416_ortak_morfolojik_kurallar_archive"
QUERIES = ROOT / "experiments/p505_tdk_toplu_denetim/toplu_431.tsv"
EARLY = ROOT / "experiments/p504_tdk_on_sozluk_istem/tdk.json"
CACHE = ROOT / "experiments/p506_kok_turetme_siniri/runs/20261221T011742309680Z/girdiler.json"
SPLIT = "P508 · TRAIN iç geliştirme, 91 adres ve yinelenen bağlamlar hariç"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","bag.py","izler.py",
         "kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md","hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P507" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 48
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P507 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P507 durumu")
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
    for f in (lock,REGISTRY,PARENT,DELTA,LEDGER,NOVEL,LEDGER.with_name("result.json"),
              CACHE,QUERIES,EARLY,PREV/"bag.py",PREV/"hedefler.json",RUN/"girdiler.json",
              RUN/"kontroller.json",RUN/"konumlar_91.tsv",CARDS/"kontrol_disi.jsonl",
              CARDS/"kontrol_yazim.json",CARDS/"kontrol_aday_eksigi.json",ROOT/"bootstrap.py",
              HERE.parent/"p506_kok_turetme_siniri/bag.py",HERE.parent/"p435_train_aday_denetimi/kanit.py",
              HERE.parent/"p424_train_kapsam/hazirla.py"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    old=read(LEDGER.with_name("result.json"))
    ctrl=read(RUN/"kontroller.json")
    samples=read(PREV/"hedefler.json")["samples"]
    rows=table(RUN/"konumlar_91.tsv")
    require(len(samples)==len(rows)==91 and {r["address"]:r["raw"] for r in rows}==samples
            and len(set(samples.values()))==71 and len({r["root"] for r in rows})==53,"P507 grubu")
    require([len(ctrl[k]) for k in ("typed","contrast","excluded")]==[132,10,78],"Kontroller")
    queries=table(QUERIES)
    require(len(queries)==431 and len({r["root"] for r in queries})==read(CACHE)["queries"]==423,
            "TDK sorgu kapsamı")
    totals=old["totals"]
    n=sum(old["stats"]["all"][k] for k in ("unique","multiple","empty","root_gap","pos_gap","path_gap"))
    correct=old["stats"]["proposals"]["match"]
    require((totals["tokens"],totals["sentences"],totals["proposals"],n,correct)==
            (364498,27512,32385,300059,28946),"P435 sayımı")
    return dict(phase="P508",previous_run=RUN.name,applied=False,samples=samples,
                expected=dict(tokens=totals["tokens"],sentences=totals["sentences"],proposals=totals["proposals"],
                    comparable=n,correct=correct,excluded_addresses=91,queries=423,parent=66417,delta=6061,
                    registry_pairs=8))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P508.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P508", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P508", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P508 hazır. BASLAT.cmd ile başlatılır."))
    print("P508", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
