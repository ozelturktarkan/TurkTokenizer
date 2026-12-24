"""P528 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p528_gelecek_yol_denetimi.dosya import save


PREV = HERE.parent / "p527_gelecek_sifat_fiil"
RUN = PREV / "runs/20261222T172654012895Z"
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
PIN = "0ba243e43087f2737918203bb6b5c3f21e5f3d4bf4585888de58ec18e737ce2b"
SPLIT = "P528 · TRAIN · 20 kayıp, 18 farklı yanlış ve 6.661 eşleşme"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P527" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 63 and len(rc["outputs"]) == 21
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P527 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P527 durumu")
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
              MAIN,PREV/"inceleme_38.tsv",PREV/"sabit_433.tsv",PREV/"koruma_6661.tsv",PREV/"kaynak_incelemesi.tsv",
              RUN/"kaynak_9.tsv",RUN/"kok_eksigi_2.tsv",RUN/"cogul_bas_14.tsv",RUN/"kayiplar.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P527 koşu izi")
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
    """Bu tabloları hazırlık ve ölçüm okur. Karar aşaması adres listesi almaz."""
    import json
    from experiments.p527_gelecek_sifat_fiil.hazirla import cohorts as previous
    prior,groups=previous()
    main=index(table(MAIN))
    require(prior.keys()==main.keys(),"P526–P527 ana alan")
    def subset(file,n):
        records=index(table(file))
        require(len(records)==n and records.keys()<=main.keys() and
                all(all(r[k]==v for k,v in main[a].items() if k in r)
                    for a,r in records.items()),rel(file))
        return records

    focus=subset(PREV/"inceleme_38.tsv",38)
    keep=set(subset(PREV/"koruma_6661.tsv",6661))
    unchanged=set(subset(PREV/"sabit_433.tsv",433))
    flags=subset(PREV/"kaynak_incelemesi.tsv",14)
    changed=set(subset(RUN/"degisimler.tsv",117))
    heads=set(subset(RUN/"cogul_bas_14.tsv",14))
    lost=set(subset(RUN/"kayiplar.tsv",20))
    wrong=set(focus)-lost
    won=keep&changed
    require(changed=={a for a,r in main.items() if r["dar26"]!=r["ek27"]} and
            changed<=groups["etkin"] and changed==won|set(focus) and not keep&set(focus)
            and len(won)==79 and lost==groups["koruma"]&changed and len(wrong)==18
            and wrong|won|unchanged==groups["odak"] and not changed&unchanged and
            heads==groups["çoğul"] and not heads&changed and set(flags)<=changed,
            "P527 değişimleri ve karşılaştırmalar")
    require(keep=={a for a,r in main.items() if r["ek27_state"]=="doğru"}
            and keep-won==groups["koruma"]-lost and
            {a for a,r in main.items() if r["ek27_state"]=="yanlış"}==
            set(focus)|unchanged|groups["eski kayıp"]|groups["kalan"]|groups["inceleme"]|groups["diğer eski"],
            "P527 ek kaynak sayımı")
    require(all(focus[a]["ek27_change"]==("lost" if a in lost else "wrong_again")
                for a in focus) and all(main[a]["branch"]=="K16.2" and
                json.loads(main[a]["rule27"])["selected"] for a in changed),"Değişim türü")
    out={name:groups[name] for name in ("çoğul","eski kayıp","çoğul koruma","eksik",
          "inceleme","kaynak","önceki eksik","kalan","diğer eski")}
    out.update({"etkin":changed,"odak":set(focus),"kayıp":lost,"farklı yanlış":wrong,
                "koruma":keep,"etkin koruma":won,"sabit koruma":keep-won,
                "diğer ana":main.keys()-keep-set(focus),"sabit hedef":unchanged,
                "kaynak izleme":set(flags),"gelecek":groups["etkin"]})
    for label,key,n in (("çekimli","finite",2),("adlaşmış","nominal",16),("farklı kök","other",20)):
        family={a for a in focus if json.loads(main[a]["ek27"])[0] in json.loads(main[a]["rivals27"])[key]}
        require(len(family)==n and family=={a for a,r in focus.items() if r["chosen_family"]==label},
                "Önceki seçim "+label)
        out[label]=family
    return main,out


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    result=read(RUN/"result.json")
    source=read(PREV/"hedefler.json")
    flags={a for data in review["source_review_examples"].values() for a in data}
    require(review["run"]==RUN.name and review["totals"]==result["totals"] and
            review["recommended_for_followup"]=="ek27" and review["next_focus_size"]==38 and
            review["next_protected"]==6661 and not review["labels_changed"] and not review["applied"]
            and review["next_structural_counts"]==dict(total=117,matched=79,prior_losses=20,wrong_again=18)
            and set(review["new_losses"])==groups["kayıp"] and flags==groups["kaynak izleme"]
            and set(review["reference_disagreement_candidates"])==groups["inceleme"],"P527 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    require(sum(r["linked_only"] for r in parts)==11613 and len(groups["diğer eski"])==452 and
            len(groups["diğer ana"])==4914 and len(groups["sabit koruma"])==6582,"Ana ve sabit gruplar")
    expected=dict(source["expected"])
    expected.update(focus=38,finite=2,nominal=16,other_root=20,old_losses=20,wrong_moves=18,
                    protected=6661,active_protected=79,fixed_protected=6582,examined=117,
                    future=1014,other_primary=4914,frozen=433,flags=14,records=31936)
    return dict(phase="P528",previous_run=RUN.name,applied=False,branches=parts,
                expected=expected,modes=["ek27","dar28","ek28"])


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P528.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P528", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P528", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P528 hazır. BASLAT.cmd ile başlatılır."))
    print("P528", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
