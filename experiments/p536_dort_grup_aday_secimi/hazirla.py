"""P536 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p536_dort_grup_aday_secimi.dosya import save
from experiments.p536_dort_grup_aday_secimi.bag import MODES, PARTS, REFERENCES, BASE as REF
from experiments.p533_kok_tur_ve_hal.bag import applicable


PREV = HERE.parent / "p535_aday_yolu_ve_baglam"
RUN = PREV / "runs/20261222T210754299597Z"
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
PIN = "42295812b34f6782e07b419465bae2c4977eaf415bb309826311321803db14ef"
SPLIT = "P536 · TRAIN · 363 uyuşmazlık, dört grup ve 6.884 koruma"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P535" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 69 and len(rc["outputs"]) == 46
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P535 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P535 durumu")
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
              MAIN,PREV/"inceleme_363.tsv",PREV/"koruma_6884.tsv",RUN/"izler.jsonl.gz",RUN/"girdiler.json",
              RUN/"tarama.json",RUN/"result.json",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    mark=read(RUN/"tarama.json")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"]
            and mark["preparation"]==rc["preparation"] and mark["trace_sha256"]==rc["outputs"]["izler.jsonl.gz"]
            and mark["control_sha256"]==rc["outputs"]["girdiler.json"] and rc["report_only"]
            and not rc["scan_repeated"] and not rc["checks_repeated"],"P535 tamamlanmış kayıt")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


TABLES={"etkin_5828":"etkin","odak_363":"odak","koruma_6884":"koruma","eski_6856":"eski koruma",
        "eski_secim_37":PARTS[0],"inceleme_93":PARTS[1],"ad_139":PARTS[2],"iyelik_94":PARTS[3],
        "onceki_134":"önceki odak","eski_acik_44":"önceki 44","eski_yol_15":"önceki 15",
        "kazanim_28":"kazanım","puan_disi_18":"aday eksiği","gelecek_373":"önceki açık",
        "eski_isaret_78":"eski işaret","baslik_cifti_2":"soru çifti",
        "risk_17":"risk","etiket_8":"inceleme","kaynak_9":"kaynak",
        "etkin_koruma_5447":"etkin koruma","sabit_koruma_1437":"sabit koruma"}
SIZES={"focus":"odak","protected":"koruma","title_pair":"soru çifti","prior_open":"önceki açık",
       "flagged_before":"eski işaret","active_gaps":"aday eksiği","active_protected":"etkin koruma",
       "fixed_protected":"sabit koruma","source_review":"kaynak","disputed":"inceleme",
       "focus35":"önceki odak","open35":"önceki 44","omissions35":"önceki 15","gains35":"kazanım",
       "old_choices":PARTS[0],"weak":PARTS[1],"noun":PARTS[2],"possessor":PARTS[3]}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "hedefler.tsv","kontroller.json","result.json","SONUC.md","tum_degisimler.tsv","acik_kalan.tsv",
         "kazanimlar.tsv","farkli_yanlis.tsv","odak_acik.tsv","aday_denetimi_363.tsv",
         "odak_disi_degisimler.tsv","yol_ozeti.tsv")


def cohorts():
    """Adresler yalnız hazırlık, kayıt karşılaştırması ve ölçüm için."""
    import json
    main=index(table(MAIN))
    def prior(file,n):
        rows=index(table(file))
        require(len(rows)==n and rows.keys()<=main.keys() and all(
            all(r[k]==v for k,v in main[a].items() if k in r) for a,r in rows.items()),rel(file))
        return set(rows)
    def sub(name,n):
        return prior(RUN/(name+".tsv"),n)
    def hit(k):
        return {a for a,r in main.items() if r[k+"_state"]=="doğru"}
    focus=prior(PREV/"inceleme_363.tsv",363)
    keep=prior(PREV/"koruma_6884.tsv",6884)
    active=sub("etkin_5828",5828)
    gaps=sub("puan_disi_18",18)
    previous=sub("odak_134",134)
    wins=sub("kazanimlar",28)
    labels=index(table(PREV/"inceleme_363.tsv"))
    require(len(main)==11613 and keep==hit(REF) and hit("ek34")==sub("koruma_6856",6856)
            and active=={a for a,r in main.items() if applicable(r["branch"],json.loads(r["ek34"]))}
            and len(keep&active)==5447 and len(keep-active)==1437 and keep==hit("ek34")|wins
            and wins<=previous and wins==sub("degisimler",28),"P535 kapsamı")
    require(focus==sub("acik_kalan",363)==active-keep-gaps and active==(active&keep)|gaps|focus
            and not (gaps&keep or gaps&focus or focus&keep) and len({b["raw"] for b in labels.values()})==227
            and focus&previous==sub("odak_acik",44),"P535 açıkları")
    groups={"etkin":active,"odak":focus,"koruma":keep,"eski koruma":hit("ek34"),
            "etkin koruma":active&keep,"sabit koruma":keep-active,"aday eksiği":gaps,
            "önceki odak":previous,"önceki 44":previous&focus,"önceki 15":sub("onerilmemis_15",15),
            "kazanım":wins,"önceki açık":sub("gelecek_373",373),"eski işaret":sub("eski_isaret_78",78),
            "soru çifti":sub("baslik_cifti_2",2),"inceleme":sub("etiket_8",8),"kaynak":sub("kaynak_9",9)}
    for group in PARTS:
        groups[group]={a for a,b in labels.items() if b["review_group"]==group}
    for a,b in labels.items():
        part=PARTS[0] if int(b["prior_hit"]) else PARTS[1] if int(b["proposed_hit"]) else b["branch"]+" öneri dışı"
        require(a in groups[part] and b["in_candidates"]==b["permitted"]=="1" and b["enabled_hit"]=="0"
                and b[REF+"_state"]=="yanlış",a+" önceki aşama")
    require([len(groups[k]) for k in PARTS]==[37,93,139,94] and not groups["önceki açık"]&active and
            all(main[a][REF+"_state"]==("doğru" if a in keep else "yanlış" if a in focus else "ölçülemedi")
                for a in active),"P535 adresleri")
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"]
            and review["recommended_for_followup"]==REF and review["next_focus_size"]==363
            and review["next_protected"]==6884 and not review["labels_changed"] and not review["applied"]
            and set(review["new_matches"])==groups["kazanım"] and set(review["remaining_focus"])==groups["önceki 44"]
            and review["next_focus_counts"]=={k:len(groups[k]) for k in PARTS},"P535 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    source=read(PREV/"hedefler.json")["expected"]
    keys=("sentences tokens eligible present gap outside primary comparison conflicts overlap persons "
          "adverbs matched_panel risks lost_multi union baseline_active prior_examined future records revised "
          "examined prior_scope previous_changes previous_focus").split()
    expected={key:source[key] for key in keys}
    expected.update({key:len(groups[g]) for key,g in SIZES.items()})
    return dict(phase="P536",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),baseline=REF,panels=list(PARTS))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P536.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id in {"check","rejects"}]
    require(all(n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str)
                for n in calls), "Sabit sınama adı bekleniyor")
    labels = [n.args[0].value for n in calls]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P536", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P536", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P536 hazır. BASLAT.cmd ile başlatılır."))
    print("P536", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
