"""P525 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p525_dort_dal_koruma.dosya import save


PREV = HERE.parent / "p524_baglam_ve_kaynak"
RUN = PREV / "runs/20261222T161601201860Z"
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
MAIN = ROOT / "experiments/p521_dort_dal_uyumu/runs/20261222T130521180288Z/ana_11613.tsv"
PIN = "e65b893a4975aa70e9686b85d567198b4794f7cbb688658a9e5c847b641af9dc"
SPLIT = "P525 · TRAIN · Dört dal, 1.580 uyuşmazlık ve 6.044 eşleşme"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P524" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 52 and len(rc["outputs"]) == 17
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P524 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P524 durumu")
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
    for f in (lock,TRAIN,CACHE,LEDGER,RULES,PREV/"bag.py",PREV/"izler.py",PREV/"kosu_incelemesi.json",
              MAIN,PREV/"sabit_1580.tsv",RUN/"odak_14.tsv",RUN/"koruma_1022.tsv",RUN/"aday_etiket_8.tsv",
              RUN/"eski_991.tsv",RUN/"risk_17.tsv",RUN/"kaynak_incelemesi_26.tsv",RUN/"kurtarma.json", RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["recovery"]==digest(RUN/"kurtarma.json") and rc["original_checkpoint"]==
            digest(PREV/"runs"/rc["recovered_from"]/"tarama.json"),"P524 onarım zinciri")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


def cohorts():
    """Ölçüm listeleri. Karar işlevine veya tarama penceresine verilmez."""
    main=index(table(MAIN))
    focus=index(table(PREV/"sabit_1580.tsv"))
    prior=index(table(RUN/"odak_14.tsv")+table(RUN/"koruma_1022.tsv"))
    disputed=index(table(RUN/"aday_etiket_8.tsv"))
    require(len(main)==11613 and len(prior)==1036 and len(focus)==1580 and len(disputed)==8,"Ana listeler")
    require({a for a,b in main.items() if b["dar"]!=b["E"]}==prior.keys() and
            {a:b for a,b in main.items() if b["dar"]==b["E"] and b["dar_state"]=="yanlış"}==focus,
            "P521 sabit alanı")
    require({a:r for a,r in prior.items() if r["ortak_state"]=="yanlış"}==disputed,"Sekiz inceleme")
    for a,r in prior.items():
        b=main[a]
        require(all(r[f]==b[f] for f in ("raw","branch","gold","E","dar","selector")),a+" P521 ve P524")
    hit={a for a,r in main.items() if a not in prior and r["dar_state"]=="doğru"}
    keep=hit|{a for a,r in prior.items() if r["ortak_state"]=="doğru"}
    require(len(hit)==5016 and len(keep)==6044 and not keep&focus.keys() and not keep&disputed.keys(),
            "6.044 koruma adresi")
    return main,focus,keep,prior,disputed


def inputs():
    from collections import Counter
    main,focus,keep,prior,disputed=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    result=read(RUN/"result.json")
    source=read(PREV/"hedefler.json")
    require(review["run"]==RUN.name and review["totals"]==result["totals"] and
            review["recommended_for_followup"]=="ortak" and review["next_focus_size"]==len(focus)
            and review["next_protected"]==len(keep) and not review["labels_changed"] and not review["applied"]
            and set(review["reference_disagreement_candidates"])==disputed.keys(),"P524 incelemesi")
    parts=[]
    for code,n,right in (("K02.2",529,3940),("K16.2",558,482),("K04.2",303,1030),("K15.3",190,592)):
        ids={a for a,r in main.items() if r["branch"]==code}
        require(len(ids&focus.keys())==n and len(ids&keep)==right,code)
        parts.append(dict(branch=code,linked_only=len(ids),focus=n,protected=right))
    require(Counter(r["genis_state"] for r in focus.values())=={"doğru":366,"sessiz":224,"yanlış":990}
            and Counter(main[a]["genis_state"] for a in keep-prior.keys())==
            {"doğru":4700,"yanlış":147,"sessiz":169},"Geniş koşul geçmişi")
    expected={k:source["expected"][k] for k in ("sentences","tokens","eligible","present","gap","outside",
       "primary","comparison","conflicts","overlap","persons","adverbs","matched_panel","risks",
       "lost_multi","union","source_review","former","sensitive","gained","previous_keep","disputed")}
    expected.update(focus=len(focus),protected=len(keep),prior=len(prior),active_protected=5016,
                    fixed_protected=1028,examined=6633,unscored=37,other_primary=3981,wide_fixed=366,
                    wide_lost=316,wide_deferred=224,prior_focus=14)
    return dict(phase="P525",previous_run=RUN.name,applied=False,branches=parts,
                expected=expected,modes=["ortak","genis","dar25","ek25"])


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P525.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P525", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P525", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P525 hazır. BASLAT.cmd ile başlatılır."))
    print("P525", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
