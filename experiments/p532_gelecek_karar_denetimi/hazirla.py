"""P532 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p532_gelecek_karar_denetimi.dosya import save
from experiments.p532_gelecek_karar_denetimi.bag import MODES, REASONS, GROUPS


PREV = HERE.parent / "p531_gelecek_kaynak_ayrimi"
RUN = PREV / "runs/20261222T190415315871Z"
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
PIN = "021493f865a9d651d626e14b69a831ee5a8740fdd9ccb0a633a68e563ee5abf7"
SPLIT = "P532 · TRAIN · 17 karar, 3 kayıp, 14 kazanım ve 6.764 koruma"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
         "bag.py","kaynak.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P531" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 79 and len(rc["outputs"]) == 32
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P531 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P531 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    recovery=read(RUN/"kurtarma.json")
    original=PREV/"runs"/rc["recovered_from"]/"receipt.json"
    require(rc["verification_only"] and rc["outputs_unchanged"] and not rc["rerun"] and
            digest(original)==rc["original_receipt"] and digest(RUN/"kurtarma.json")==rc["recovery_sha256"]
            and read(original)["outputs"]==recovery["outputs"]==rc["outputs"],"P531 ilk kayıt ve denetim")
    lock = ROOT / "releases/p21-stable/lock.json"
    meta=read(lock)
    for name in ("upstream/base/data/lexicon-combined.dict","data/s04/lexicon-additions.dict",
                 "data/s06e-r5/lexical-readings.json","registry/s05-v0.3.1.json","surface_search_p9.py","projection_p11.py","projection_paths_p21.py","morphology_p11.py",
                 "typed_candidates_p21.py","surface_candidates_p21.py","upstream/base/src/r5/lexicon.py",
                 "pipeline_p21.py","path_ranker_p21.py","context_p19.py","context_p21.py",
                 "boundary_p20.py","boundary_p21.py","candidates_p21.py","candidates_p11.py"):
        pin(ROOT/name,meta["files_sha256"][name])
    for f in (lock,TRAIN,CACHE,LEDGER,RULES,PREV/"bag.py",PREV/"izler.py",PREV/"kosu_incelemesi.json",
              MAIN,PREV/"inceleme_17.tsv",PREV/"koruma_6764.tsv",PREV/"gelecek_375.tsv",PREV/"baslik_cifti.tsv",
              RUN/"bulunma_2.tsv",RUN/"etkin_937.tsv",RUN/"ayri_77.tsv",RUN/"kaynak_adaylari.tsv",
              RUN/"kaynak_9.tsv",RUN/"kok_eksigi_2.tsv",RUN/"cogul_bas_14.tsv",RUN/"kayiplar.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P531 koşu izi")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


TABLES={"etkin_17":"etkin","kayip_3":"odak","kazanim_14":"etkin koruma","koruma_6764":"koruma",
        "baslik_cifti_2":"soru çifti","ayri_77":"ayrı","onceki_40":"önceki kırk","diger_36":"diğer kazanım",
        "bulunma_2":"bulunma","cogul_bas_14":"çoğul baş","kaynak_inceleme_14":"kaynak izleme",
        "kok_eksigi_2":"eksik","risk_17":"risk","etiket_8":"inceleme","kaynak_9":"kaynak",
        "sekilde_10":"eş bağlam","eski_isaret_77":"eski işaret","onceki_acik_375":"önceki açık"}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "dort_grup.tsv","kontroller.json","result.json","SONUC.md","kaynak_adaylari.tsv",
         "kaynak_ozeti.tsv","tum_degisimler.tsv","acik_kalan.tsv")


def cohorts():
    """Adresler yalnız hazırlık ve ölçümde kullanılır."""
    main=index(table(MAIN))
    require(len(main)==11613,"P531 ana alan")
    def subset(file,n):
        rows=index(table(file))
        require(len(rows)==n and rows.keys()<=main.keys() and
                all(all(r[k]==v for k,v in main[a].items() if k in r)
                    for a,r in rows.items()),rel(file))
        return set(rows)
    import json
    future=subset(RUN/"etkin_937.tsv",937)|subset(RUN/"ayri_77.tsv",77)
    keep=subset(PREV/"koruma_6764.tsv",6764)
    active=subset(PREV/"inceleme_17.tsv",17)
    focus=subset(RUN/"kayiplar.tsv",3)
    prior=subset(PREV/"gelecek_375.tsv",375)
    pair=subset(PREV/"baslik_cifti.tsv",2)
    won=keep&active
    require(keep=={a for a,r in main.items() if r["ek31_state"]=="doğru"} and
            active=={a for a,r in main.items() if r["ek30"]!=r["ek31"]}==subset(RUN/"degisimler.tsv",17)
            and len(won)==14 and active-keep==focus and active<=future and len(future)==1014 and
            prior=={a for a in future if main[a]["ek31_state"]=="yanlış"} and
            focus==prior&active and len(pair&focus)==len(pair&keep)==1 and not pair&won,"P531 kararları")
    for a in active:
        r=main[a]
        require(r["branch"]=="K16.2" and r["dar26"]==r["ek30"] and
                json.loads(r["rule31"])["selected"] and r["reason"] in GROUPS and
                r["ek30_state"]==("doğru" if a in focus else "yanlış") and
                r["ek31_state"]==("yanlış" if a in focus else "doğru"),a+" yollar")
    groups={"etkin":active,"odak":focus,"koruma":keep,"etkin koruma":won,
            "sabit koruma":keep-active,"diğer ana":main.keys()-keep-focus,
            "diğer kazanım":subset(RUN/"diger_36.tsv",36),"önceki kırk":subset(RUN/"onceki_40.tsv",40),
            "ayrı":future-subset(RUN/"etkin_937.tsv",937),"gelecek":future,"eksik":subset(RUN/"kok_eksigi_2.tsv",2),
            "eş bağlam":subset(RUN/"sekilde_10.tsv",10),"soru çifti":pair,"önceki açık":prior,
            "eski işaret":subset(RUN/"kaynak_adaylari.tsv",77),
            "bulunma":subset(RUN/"bulunma_2.tsv",2),"çoğul baş":subset(RUN/"cogul_bas_14.tsv",14),
            "kaynak izleme":subset(RUN/"kaynak_inceleme_14.tsv",14),
            "inceleme":subset(RUN/"etiket_8.tsv",8),"kaynak":subset(RUN/"kaynak_9.tsv",9)}
    require(groups["ayrı"]<=keep-active and groups["eski işaret"]<=future and
            groups["eksik"]<=future-active and len(groups["diğer ana"])==4846 and
            len(groups["eski işaret"]&active)==11 and len(groups["eski işaret"]&focus)==2 and
            len({main[a]["gold"] for a in pair})==2 and len({main[a]["ek31"] for a in pair})==1,
            "P531 ayrı kontroller")
    for code,n,lost in (("başlık",5,1),("aktarım",5,2),("derece",2,0),("durum",5,0)):
        ids={a for a in active if GROUPS[main[a]["reason"]]==code}
        require(len(ids)==n and len(ids&focus)==lost,code)
        groups[code]=ids
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"] and
            review["recommended_for_followup"]=="ek31" and review["next_focus_size"]==17 and
            review["next_protected"]==6764 and not review["labels_changed"] and not review["applied"]
            and set(review["new_losses"])==groups["odak"] and
            set(review["next_comparison_addresses"])==groups["soru çifti"]-groups["odak"],"P531 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    require(sum(r["linked_only"] for r in parts)==11613 and len(groups["sabit koruma"])==6750,
            "Ana kapsam")
    source=read(PREV/"hedefler.json")["expected"]
    keys=("sentences tokens eligible present gap outside primary comparison conflicts overlap persons "
          "adverbs matched_panel risks lost_multi union disputed baseline_active source_review plural "
          "prior_examined unscored future flags records revised locatives").split()
    expected={key:source[key] for key in keys}
    expected.update(focus=3,protected=6764,active_protected=14,fixed_protected=6750,examined=17,
                    other_primary=4846,other_gains=36,separate=77,previous_changes=17,previous_batch=40,mixed=10,
                    title_pair=2,prior_open=375,flagged_before=77,prior_scope=937)
    return dict(phase="P532",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),reasons=REASONS)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P532.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P532", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P532", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P532 hazır. BASLAT.cmd ile başlatılır."))
    print("P532", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
