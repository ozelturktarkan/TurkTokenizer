"""P535 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p535_aday_yolu_ve_baglam.dosya import save
from experiments.p535_aday_yolu_ve_baglam.bag import MODES
from experiments.p533_kok_tur_ve_hal.bag import applicable


PREV = HERE.parent / "p534_kok_ve_bag_secimi"
RUN = PREV / "runs/20261222T202155390962Z"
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
PIN = "9964215b2a0dc8672de7dc6eae2b52590f9eec3c1644616844eed056b57d232e"
SPLIT = "P535 · TRAIN · 134 karar, 15 aday yolu ve 6.856 koruma"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P534" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 70 and len(rc["outputs"]) == 43
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P534 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P534 durumu")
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
              MAIN,PREV/"inceleme_134.tsv",PREV/"koruma_6856.tsv",RUN/"gelecek_373.tsv",RUN/"baslik_cifti_2.tsv",
              RUN/"odak_260.tsv",RUN/"etkin_5828.tsv",PREV/"karsilastirma_36.tsv",RUN/"sag_28.tsv",
              RUN/"kaynak_9.tsv",RUN/"puan_disi_18.tsv",RUN/"kayiplar.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P534 koşu izi")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


PARTS=("kazanım","yeni kayıp","önceki hedef","diğer açık")
TABLES={"etkin_5828":"etkin","odak_134":"odak","koruma_6856":"koruma","eski_6812":"eski koruma",
        "dar_6851":"dar koruma","kazanim_62":PARTS[0],"kayip_18":PARTS[1],
        "hedef_38":PARTS[2],"diger_16":PARTS[3],"eski_secim_56":"eski seçim",
        "esit_1":"eşitlik","onerilmemis_15":"önerilmemiş","onceki_260":"önceki odak",
        "farkli_36":"farklı seçim","sag_28":"sağ komşu","puan_disi_18":"aday eksiği",
        "gelecek_373":"önceki açık","eski_isaret_78":"eski işaret","baslik_cifti_2":"soru çifti",
        "risk_17":"risk","etiket_8":"inceleme","kaynak_9":"kaynak",
        "diger_6794":"odak dışı koruma","eski_kayip_35":"ilk hedef","eski_ek_3":"ikinci hedef"}
SIZES={"focus":"odak","protected":"koruma","title_pair":"soru çifti","prior_open":"önceki açık",
       "flagged_before":"eski işaret","active_gaps":"aday eksiği","active_protected":"etkin koruma",
       "fixed_protected":"sabit koruma","source_review":"kaynak","disputed":"inceleme",
       "focus_protected":"kazanım","outside_protected":"odak dışı koruma","recover":"yeni kayıp",
       "previous_targets":"önceki hedef","other_open":"diğer açık","previous_focus":"önceki odak",
       "different":"farklı seçim","neighbors":"sağ komşu","never":"önerilmemiş",
       "not_chosen":"eşitlik","chosen_before":"eski seçim","first":"ilk hedef","second":"ikinci hedef"}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "hedefler.tsv","kontroller.json","result.json","SONUC.md","tum_degisimler.tsv","acik_kalan.tsv",
         "kazanimlar.tsv","farkli_yanlis.tsv","odak_acik.tsv","aday_denetimi_15.tsv",
         "odak_disi_degisimler.tsv","yol_ozeti.tsv")


def cohorts():
    """Yalnız hazırlık ve ölçüm. Yeni karar katmanı bu tablolara erişmez."""
    import json
    main=index(table(MAIN))
    def prior(file,n):
        rows=index(table(file))
        require(len(rows)==n and rows.keys()<=main.keys() and
                all(all(r[k]==v for k,v in main[a].items() if k in r)
                    for a,r in rows.items()),rel(file))
        return set(rows)
    def sub(name,n):
        return prior(RUN/(name+".tsv"),n)
    def hit(k):
        return {a for a,r in main.items() if r[k+"_state"]=="doğru"}
    focus=prior(PREV/"inceleme_134.tsv",134)
    keep=prior(PREV/"koruma_6856.tsv",6856)
    base=hit("ekli33")
    narrow=hit("dar34")
    active=sub("etkin_5828",5828)
    gaps=sub("puan_disi_18",18)
    prev=sub("odak_260",260)
    diff=prior(PREV/"karsilastirma_36.tsv",36)
    labels=index(table(PREV/"inceleme_134.tsv"))
    absent={a for a,r in labels.items() if r["in_proposals"]=="0"}
    tie={a for a,r in labels.items() if r["selected_by_any"]=="0"}-absent
    first=sub("kayip_52",52)-keep
    second=sub("ortak_46",46)-keep
    require(len(main)==11613 and active=={a for a,r in main.items() if
            applicable(r["branch"],json.loads(r["ek32"]))} and keep==hit("ek34")
            and base==sub("koruma_6812",6812) and len(narrow)==6851,"P534 kararları")
    require(focus<=prev<=active and not focus&gaps and focus==prev-keep-gaps|sub("kazanimlar",62)
            and len({main[a]["raw"] for a in focus})==99 and len(keep&focus)==62
            and len(absent)==15 and len(tie)==1 and
            diff=={a for a,r in main.items() if r["ek34"]!=r["dar34"]} and diff<=focus,
            "134 adresin kapsamı")
    groups={"etkin":active,"odak dışı etkin":active-focus,"odak":focus,"koruma":keep,"dar koruma":narrow,"eski koruma":base,
            "etkin koruma":active&keep,"sabit koruma":keep-active,"odak dışı koruma":keep-focus,
            "aday eksiği":gaps,"önceki odak":prev,"farklı seçim":diff,
            PARTS[0]:keep-base,PARTS[1]:base-keep,PARTS[2]:first|second,PARTS[3]:absent|tie,
            "eski seçim":focus-keep-absent-tie,"önerilmemiş":absent,"eşitlik":tie,
            "ilk hedef":first,"ikinci hedef":second,"sağ komşu":sub("sag_28",28),
            "önceki açık":sub("gelecek_373",373),"eski işaret":sub("eski_isaret_78",78),
            "soru çifti":sub("baslik_cifti_2",2),"inceleme":sub("etiket_8",8),"kaynak":sub("kaynak_9",9)}
    require(all(groups[k]=={a for a,b in labels.items() if b["review_group"]==k} for k in PARTS) and
            [len(groups[k]) for k in PARTS]==[62,18,38,16] and
            all(b["permitted"]==b["in_candidates"]=="1" for b in labels.values()) and
            groups["yeni kayıp"]==sub("kayiplar",18) and len(groups["eski seçim"])==56 and
            len(keep&active)==5419 and len(keep-active)==1437 and len(first)==35 and len(second)==3 and
            not groups["önceki açık"]&active,"P534 grupları")
    require(all(main[a]["ek34_state"]==("doğru" if a in keep else "ölçülemedi" if a in gaps else "yanlış")
                for a in active),"P534 temel durumlar")
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"]
            and review["recommended_for_followup"]=="ek34" and review["next_focus_size"]==134
            and review["next_protected"]==6856 and not review["labels_changed"] and not review["applied"]
            and set(review["new_losses"])==groups["yeni kayıp"]
            and set(review["outside_prior_proposals"])==groups["önerilmemiş"]
            and set(review["proposed_not_selected"])==groups["eşitlik"] and
            review["next_focus_counts"]=={k:len(groups[k]) for k in PARTS},"P534 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    source=read(PREV/"hedefler.json")["expected"]
    keys=("sentences tokens eligible present gap outside primary comparison conflicts overlap persons "
          "adverbs matched_panel risks lost_multi union disputed baseline_active source_review "
          "prior_examined future records revised examined title_pair prior_open flagged_before prior_scope "
          "previous_changes active_gaps").split()
    expected={key:source[key] for key in keys}
    expected.update({key:len(groups[g]) for key,g in SIZES.items()})
    return dict(phase="P535",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),baseline="ek34",panels=list(PARTS))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P535.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P535", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P535", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P535 hazır. BASLAT.cmd ile başlatılır."))
    print("P535", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
