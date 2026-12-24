"""P527 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p527_gelecek_sifat_fiil.dosya import save


PREV = HERE.parent / "p526_obek_ve_rakip_yol"
RUN = PREV / "runs/20261222T170702129090Z"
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
PIN = "56700e0029b2a05b5041098ed64c243545cb7f8273f8d5326e3bdd966267f31f"
SPLIT = "P527 · TRAIN · 530 gelecek zaman ve sıfat-fiil, 14 çoğul baş ve 6.602 eşleşme"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P526" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 61 and len(rc["outputs"]) == 19
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P526 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P526 durumu")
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
              MAIN,PREV/"gelecek_530.tsv",PREV/"cogul_bas_14.tsv",PREV/"koruma_6602.tsv",PREV/"kalan_33.tsv",
              RUN/"kaynak_9.tsv",RUN/"aday_eksigi_5.tsv",RUN/"odak_56.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P526 koşu izi")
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
    """Ölçüm adresleri. Tarayıcı bu listelerle karar vermez."""
    import json
    main=index(table(MAIN))
    focus=index(table(PREV/"gelecek_530.tsv"))
    heads=index(table(PREV/"cogul_bas_14.tsv"))
    keep=index(table(PREV/"koruma_6602.tsv"))
    remaining=index(table(PREV/"kalan_33.tsv"))
    disputed=index(table(RUN/"etiket_8.tsv"))
    source=index(table(RUN/"kaynak_9.tsv"))
    gaps=index(table(RUN/"aday_eksigi_5.tsv"))
    for group,n in ((main,11613),(focus,530),(heads,14),(keep,6602),(remaining,33),
                    (disputed,8),(source,9),(gaps,5)):
        require(len(group)==n and all(all(r[k]==v for k,v in main[a].items() if k in r)
                for a,r in group.items()),"P526 adres ve sütun denetimi "+str(n))
    def is_future(r):
        paths=json.loads(r["dar26"])
        if r["branch"]!="K16.2" or len(paths)!=1 or paths==["!"]:
            return False
        root,pos,events,end=json.loads(paths[0])
        return pos=="VERB" and end=="ADJ" and any(t=="PART_FUT" for t,_ in events)
    active={a for a,r in main.items() if is_future(r)}
    missing={a for a in active if main[a]["dar26_state"]=="ölçülemedi"}
    retained=keep.keys()&active
    lost=heads.keys()-keep.keys()
    unchanged={a for a,r in main.items() if r["cohort"]=="değişmeyen"}-focus.keys()
    require({a for a,r in main.items() if r["dar26_state"]=="doğru"}==keep.keys()
            and {a for a,r in main.items() if r["dar26_state"]=="yanlış"}==
            focus.keys()|lost|remaining.keys()|disputed.keys()|unchanged,"P526 kararları")
    require(len(active)==1014 and len(retained)==475 and len(missing)==2 and
            all(main[a]["status"]=="root_gap" for a in missing) and len(lost)==7 and
            not heads.keys()&focus.keys() and heads.keys()<=active and
            active==focus.keys()|lost|retained|missing and not gaps.keys()&active,"K16.2 alanı")
    require(all(r["dar26_change"]==("lost" if a in lost else "fixed") and r["finite25"]=="1"
                and r["finite26"]=="0" for a,r in heads.items()),"Önceki çoğul ad başları")
    groups={"etkin":active,"odak":set(focus),"çoğul":set(heads),"eski kayıp":lost,
            "çoğul koruma":heads.keys()&keep.keys(),"eksik":missing,"koruma":set(keep),
            "etkin koruma":retained,"sabit koruma":keep.keys()-active,"inceleme":set(disputed),
            "kaynak":set(source),"önceki eksik":set(gaps),"kalan":set(remaining),"diğer eski":unchanged,
            "diğer ana":main.keys()-keep.keys()-active}
    for label,code,n in (("çekimli","finite",312),("adlaşmış","nominal",183),("farklı kök","other",35)):
        groups[label]={a for a,r in focus.items() if r["source_group"]==code}
        require(len(groups[label])==n,"Kaynak ayrımı "+code)
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    result=read(RUN/"result.json")
    source=read(PREV/"hedefler.json")
    require(review["run"]==RUN.name and review["totals"]==result["totals"] and
            review["recommended_for_followup"]=="dar26" and review["next_focus_size"]==530 and
            review["next_protected"]==6602 and not review["labels_changed"] and not review["applied"]
            and review["next_focus_counts"]=={"finite":312,"nominal":183,"other":35}
            and set(review["new_losses"])==groups["eski kayıp"] and
            set(review["reference_disagreement_candidates"])==groups["inceleme"],"P526 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    require(sum(r["linked_only"] for r in parts)==11613 and len(groups["diğer eski"])==452 and
            len(groups["diğer ana"])==4472 and len(groups["sabit koruma"])==6127,"Ana ve sabit gruplar")
    expected={k:source["expected"][k] for k in ("sentences","tokens","eligible","present","gap","outside",
       "primary","comparison","conflicts","overlap","persons","adverbs","matched_panel","risks",
       "lost_multi","union","disputed","baseline_active","source_review")}
    expected.update(focus=530,finite=312,nominal=183,other_root=35,plural=14,prior_lost=7,
                    plural_kept=7,protected=6602,active_protected=475,fixed_protected=6127,
                    examined=1014,prior_examined=644,unscored=2,other_primary=4472,
                    prior_gaps=5,remaining=33,unchanged=452)
    return dict(phase="P527",previous_run=RUN.name,applied=False,branches=parts,
                expected=expected,modes=["dar26","dar27","ek27"])


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P527.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P527", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P527", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P527 hazır. BASLAT.cmd ile başlatılır."))
    print("P527", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
