"""P520 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p520_yinelemeli_denetim.dosya import save


PREV = HERE.parent / "p519_obek_yuklem_bagi"
RUN = PREV / "runs/20261222T000614371671Z"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"
CACHE = ROOT / "experiments/p508_train_lik_aktarimi/runs/20261221T195124814305Z/izler.jsonl.gz"
LEDGER = ROOT / "experiments/p435_train_aday_denetimi/runs/20261218T022834536004Z/konumlar.jsonl.gz"
RULES = ROOT / "experiments/p417_baglam_isaretleri_archive/dallar.json"
OBS = ROOT / "experiments/p501_isaret_erisimi/runs/20261220T230533412489Z"
FORM = ROOT / "experiments/p502_ortak_isaret_maliyeti/runs/20261220T232853451625Z"
STAGES = (
    ROOT / "experiments/p514_iyelik_train_aktarimi/runs/20261221T223605852768Z",
    ROOT / "experiments/p515_iyelik_uzak_bag/runs/20261221T225239468930Z",
    ROOT / "experiments/p516_iyelik_obek_siniri/runs/20261221T230812078153Z",
    ROOT / "experiments/p517_tamlayan_tek_yol/runs/20261221T232548213188Z",
    ROOT / "experiments/p518_iyelik_zarf_ayrimi/runs/20261221T234534987685Z",
    ROOT / "experiments/p519_obek_yuklem_bagi/runs/20261222T000614371671Z",
)
BASE = STAGES[0]
PIN = "a029c7a77fd5f61f17028dda6457c5e7aa121fa529095022bc284a54ab2607c6"
SPLIT = "P520 · TRAIN · 18 dal ve altı aşamanın ortak denetimi"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
         "bag.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
         "hedefler.json","envanter_62.tsv")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P519" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 79
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P519 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P519 durumu")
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
    for f in (lock,TRAIN,CACHE,LEDGER,RULES,PREV/"bag.py",PREV/"kosu_incelemesi.json",
              PREV/"KOSU-INCELEMESI.md",RUN/"girdiler.json",RUN/"result.json",RUN/"koruma_1834.tsv",
              RUN/"ana_2339.tsv",BASE/"kisiler.tsv",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",OBS/"dallar_62.tsv",OBS/"isaretler_98.tsv",FORM/"dallar_18.tsv",
              FORM/"izler.jsonl.gz",FORM/"girdiler.json",FORM/"kosullar.tsv",FORM.parents[1]/"hedefler.json",
              FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              *(s/"izler.jsonl.gz" for s in STAGES),*(s.parents[1]/"bag.py" for s in STAGES)):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    import csv
    import io
    from .dosya import atomic
    review=read(PREV/"kosu_incelemesi.json")
    require(review["totals"]==read(RUN/"result.json")["totals"] and review["run"]==RUN.name and
            not review["labels_changed"],"P519 sonuçları")
    specs=read(FORM.parents[1]/"hedefler.json")
    branches=table(OBS/"dallar_62.tsv")
    signals=table(OBS/"isaretler_98.tsv")
    live={r["branch"]:r for r in table(FORM/"dallar_18.tsv")}
    require(len(branches)==len({r["branch"] for r in branches})==62 and len(signals)==98 and
            len(specs["flags"])==12 and len(live)==18 and set(live)==set(specs["branches"]) and
            all(int(r["linked"]) for r in live.values()) and sum(bool(int(r["present"])) for r in live.values())==17,
            "P501 ve P502 dalları")
    inventory=io.StringIO(newline="")
    writer=csv.writer(inventory,delimiter="\t",lineterminator="\n")
    writer.writerow(["dal","okuma","ortak_tarama","P502_öneri","P502_kaynak_yolu","eksik_işaret","sözdizimi","anlam"])
    for b in branches:
        k=b["branch"]
        row=live.get(k,{})
        writer.writerow([k,b["reading"],"kısmi" if row else "uyarlama gerekli",row.get("linked",""),
                         row.get("present",""),b["missing"],b["syntax"],b["semantics"]])
    text="\ufeff"+inventory.getvalue()
    catalog=HERE/"envanter_62.tsv"
    if (HERE/"LATEST_RUN.txt").exists():
        require(catalog.read_bytes()==text.encode("utf8"),"Dal listesi değişti")
    else:
        atomic(catalog,text)
    require(read(FORM/"girdiler.json")["compared"]==295907 and read(RUN/"girdiler.json")["main"]==2339
            and len(read(BASE.parents[1]/"hedefler.json")["samples"])==807,"TRAIN grupları")
    return dict(phase="P520",previous_run=RUN.name,applied=False,branches=sorted(live),flags=specs["flags"],
        expected=dict(sentences=27512,tokens=364498,eligible=295907,present=287389,gap=8050,outside=468,
                      branches=18,stages=6,traced=19252,paired=16869,panel=2339,excluded=807,
                      protected=1834,adverbs=41,matched_panel=257,configs=6))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P520.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P520", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P520", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P520 hazır. BASLAT.cmd ile başlatılır."))
    print("P520", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
