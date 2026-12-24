"""P530 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p530_gelecek_bas_siniri.dosya import save
from experiments.p530_gelecek_bas_siniri.bag import MODES, REASONS


PREV = HERE.parent / "p529_gelecek_obek_bagi"
RUN = PREV / "runs/20261222T182106763581Z"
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
PIN = "3cb80bb8854253c1a05072a0e71e76be84e0b5f50eac30cac40ab37a9ed6f08a"
SPLIT = "P530 · TRAIN · Dört kural, 7 kayıp, 33 kazanım ve 6.746 eşleşme"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P529" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 68 and len(rc["outputs"]) == 25
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P529 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P529 durumu")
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
              MAIN,PREV/"inceleme_40.tsv",PREV/"koruma_6746.tsv",PREV/"gelecek_393.tsv",RUN/"bulunma_2.tsv",
              RUN/"kaynak_9.tsv",RUN/"kok_eksigi_2.tsv",RUN/"cogul_bas_14.tsv",RUN/"kayiplar.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P529 koşu izi")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


TABLES={"etkin_40":"etkin","kayip_7":"odak","kazanim_33":"etkin koruma","koruma_6746":"koruma",
        "diger_36":"diğer kazanım","bulunma_2":"bulunma","cogul_bas_14":"çoğul baş",
        "kaynak_inceleme_14":"kaynak izleme","kok_eksigi_2":"eksik","risk_17":"risk",
        "etiket_8":"inceleme","kaynak_9":"kaynak","onceki_386":"önceki açık"}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "dort_kural.tsv","kontroller.json","result.json","SONUC.md")


def cohorts():
    """Listeler hazırlık ve ölçüm içindir. Karar işlevine verilmez."""
    import json
    main=index(table(MAIN))
    require(len(main)==11613,"P529 ana alan")
    def subset(file,n):
        rows=index(table(file))
        require(len(rows)==n and rows.keys()<=main.keys() and
                all(all(r[k]==v for k,v in main[a].items() if k in r)
                    for a,r in rows.items()),rel(file))
        return set(rows)
    active=subset(PREV/"inceleme_40.tsv",40)
    keep=subset(PREV/"koruma_6746.tsv",6746)
    unresolved=subset(PREV/"gelecek_393.tsv",393)
    focus=subset(RUN/"kayiplar.tsv",7)
    previous=subset(RUN/"degisimler.tsv",76)
    future={a for a,r in main.items() if r["examined"]=="1"}
    fixed=previous-active
    won=keep&active
    require(keep=={a for a,r in main.items() if r["ek29_state"]=="doğru"} and
            previous=={a for a,r in main.items() if r["ek28"]!=r["ek29"]} and
            active=={a for a in previous if main[a]["reason"] in REASONS.values()} and
            focus==active-keep and len(won)==33 and len(fixed)==36 and fixed<=keep and
            len(future)==1014 and previous<=future and
            unresolved=={a for a in future if main[a]["ek29_state"]=="yanlış"} and
            unresolved&active==focus,"P529 kararları")
    require(all(r["branch"]=="K16.2" and r["ek28"]==r["dar26"] and
                json.loads(r["rule29"])["selected"] and
                r["ek28_state"]==("doğru" if a in focus else "yanlış") and
                r["ek29_state"]==("yanlış" if a in focus else "doğru")
                for a,r in main.items() if a in active),"P529 öneri çifti")
    groups={"etkin":active,"odak":focus,"koruma":keep,"etkin koruma":won,
            "sabit koruma":keep-active,"diğer ana":main.keys()-keep-focus,
            "diğer kazanım":fixed,"önceki açık":unresolved-focus,"gelecek":future,
            "bulunma":subset(RUN/"bulunma_2.tsv",2),"çoğul baş":subset(RUN/"cogul_bas_14.tsv",14),
            "kaynak izleme":subset(RUN/"kaynak_inceleme_14.tsv",14),"eksik":subset(RUN/"kok_eksigi_2.tsv",2),
            "inceleme":subset(RUN/"etiket_8.tsv",8),"kaynak":subset(RUN/"kaynak_9.tsv",9)}
    require(groups["bulunma"]<=keep-active and groups["eksik"]<=future-active and
            not (groups["çoğul baş"]|groups["kaynak izleme"])&active and
            len(keep&future)==619 and len(groups["diğer ana"])==4860,
            "Ayrı denetimler")
    for code,n,lost in (("tamlayan",24,4),("birinci",14,1),("mastar",1,1),("çoğul",1,1)):
        ids={a for a in active if main[a]["reason"]==REASONS[code]}
        require(len(ids)==n and len(ids&focus)==lost,"P529 gerekçe "+code)
        groups[code]=ids
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"] and
            review["recommended_for_followup"]=="ek29" and review["next_focus_size"]==40 and
            review["next_protected"]==6746 and not review["labels_changed"] and not review["applied"]
            and set(review["new_losses"])==groups["odak"] and set(review["next_reasons"])==set(REASONS.values())
            and set(review["next_comparison_addresses"])==groups["bulunma"],"P529 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    require(sum(r["linked_only"] for r in parts)==11613 and len(groups["sabit koruma"])==6713,
            "Ana kapsam")
    source=read(PREV/"hedefler.json")["expected"]
    keys=("sentences tokens eligible present gap outside primary comparison conflicts overlap persons "
          "adverbs matched_panel risks lost_multi union disputed baseline_active source_review plural "
          "prior_examined unscored future flags records revised locatives").split()
    expected={key:source[key] for key in keys}
    expected.update(focus=7,protected=6746,active_protected=33,fixed_protected=6713,examined=40,
                    other_primary=4860,other_gains=36,prior_open=386,previous_changes=76)
    return dict(phase="P530",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),reasons=REASONS)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P530.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P530", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P530", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P530 hazır. BASLAT.cmd ile başlatılır."))
    print("P530", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
