"""P526 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p526_obek_ve_rakip_yol.dosya import save


PREV = HERE.parent / "p525_dort_dal_koruma"
RUN = PREV / "runs/20261222T164222397799Z"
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
MAIN = RUN / "ana_11613.tsv"
PIN = "94322efeb8fba4017c3a0cab0c80b406c3d8b5fac6b1fba7c8215318e27e00a4"
SPLIT = "P526 · TRAIN · 41 kayıp, 15 farklı yanlış, beş aday eksikliği ve 6.586 eşleşme"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P525" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 63 and len(rc["outputs"]) == 18
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P525 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P525 durumu")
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
              MAIN,PREV/"inceleme_56.tsv",PREV/"aday_eksigi_5.tsv",PREV/"koruma_6586.tsv",PREV/"sabit_982.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P525 koşu izi")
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
    """Kayıtlı ölçüm grupları tarama kuralının girdisi değildir."""
    main=index(table(MAIN))
    changed=index(table(RUN/"degisimler.tsv"))
    focus=index(table(PREV/"inceleme_56.tsv"))
    gaps=index(table(PREV/"aday_eksigi_5.tsv"))
    keep=index(table(PREV/"koruma_6586.tsv"))
    same=index(table(PREV/"sabit_982.tsv"))
    disputed=index(table(RUN/"etiket_8.tsv"))
    for group,n in ((main,11613),(changed,644),(focus,56),(gaps,5),(keep,6586),(same,982),(disputed,8)):
        require(len(group)==n and all(all(r[k]==v for k,v in main[a].items() if k in r)
                for a,r in group.items()),"P525 adres ve sütun denetimi "+str(n))
    require({a for a,r in main.items() if r["ek25"]!=r["ortak"]}==changed.keys() and
            {a for a,r in changed.items() if r["ek25_state"]=="yanlış"}==focus.keys() and
            {a for a,r in changed.items() if r["ek25_state"]=="ölçülemedi"}==gaps.keys() and
            {a for a,r in main.items() if r["ek25_state"]=="doğru"}==keep.keys() and
            {a for a,r in main.items() if r["ek25_state"]=="yanlış"}==focus.keys()|same.keys()|disputed.keys(),
            "P525 grupları")
    require(all(r["ek25_change"]==("lost" if r["ortak_state"]=="doğru" else "wrong_again")
                and r["ortak_state"] in ("doğru","yanlış") for r in focus.values()),"P525 kayıpları")
    review=read(PREV/"kosu_incelemesi.json")
    examples=[a for pair in review["source_review_examples"] for a in pair]
    require(len(examples)==len(set(examples))==9 and set(examples)<=changed.keys(),"Karşılaştırmalı okuma")
    groups={"etkin":set(changed),"odak":set(focus),"eksik":set(gaps),"koruma":set(keep),
            "kayıp":{a for a,r in focus.items() if r["ek25_change"]=="lost"},
            "farklı yanlış":{a for a,r in focus.items() if r["ek25_change"]=="wrong_again"},
            "etkin koruma":keep.keys()&changed.keys(),"sabit koruma":keep.keys()-changed.keys(),
            "değişmeyen":set(same),"inceleme":set(disputed),"kaynak":set(examples),
            "diğer ana":main.keys()-keep.keys()-focus.keys()-gaps.keys()-same.keys()-disputed.keys()}
    return main,groups


def inputs():
    from collections import Counter
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    result=read(RUN/"result.json")
    source=read(PREV/"hedefler.json")
    require(review["run"]==RUN.name and review["totals"]==result["totals"] and
            review["recommended_for_followup"]=="ek25" and review["next_focus_size"]==56 and
            review["next_protected"]==6586 and not review["labels_changed"] and not review["applied"]
            and set(review["reference_disagreement_candidates"])==groups["inceleme"],"P525 incelemesi")
    parts=[]
    for code,lost,wrong,protected,gap in (("K02.2",6,3,4217,1),("K16.2",12,3,495,1),
                                        ("K04.2",23,4,1101,0),("K15.3",0,5,773,3)):
        ids={a for a,r in main.items() if r["branch"]==code}
        require([len(ids&groups[k]) for k in ("kayıp","farklı yanlış","koruma","eksik")]==
                [lost,wrong,protected,gap] and len(ids&groups["odak"])==review["next_focus_counts"][code],code)
        parts.append(dict(branch=code,linked_only=len(ids),focus=lost+wrong,prior_lost=lost,
                          wrong_again=wrong,protected=protected,gaps=gap,active=len(ids&groups["etkin"])))
    require(Counter(main[a]["status"] for a in groups["eksik"])=={"root_gap":4,"pos_gap":1}
            and len(groups["etkin koruma"])==583 and len(groups["sabit koruma"])==6003,"Koruma ve eksikler")
    expected={k:source["expected"][k] for k in ("sentences","tokens","eligible","present","gap","outside",
       "primary","comparison","conflicts","overlap","persons","adverbs","matched_panel","risks",
       "lost_multi","union","disputed")}
    expected.update(focus=56,prior_lost=41,prior_wrong=15,protected=6586,active_protected=583,
                    fixed_protected=6003,examined=644,unscored=5,other_primary=3976,unchanged=982,
                    source_review=9,baseline_active=6633)
    require(expected["other_primary"]==len(groups["diğer ana"]),"Diğer ana konumlar")
    return dict(phase="P526",previous_run=RUN.name,applied=False,branches=parts,
                expected=expected,modes=["ek25","dar26","ek26"])


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P526.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P526", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P526", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P526 hazır. BASLAT.cmd ile başlatılır."))
    print("P526", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
