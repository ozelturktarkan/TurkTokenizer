"""P534 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p534_kok_ve_bag_secimi.dosya import save
from experiments.p534_kok_ve_bag_secimi.bag import MODES
from experiments.p533_kok_tur_ve_hal.bag import applicable


PREV = HERE.parent / "p533_kok_tur_ve_hal"
RUN = PREV / "runs/20261222T193832352850Z"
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
PIN = "02580a4959dfc83fd080a1947515c19befb7c91b1f184089a1dc74378c891215"
OLDER = HERE.parent/"p531_gelecek_kaynak_ayrimi/runs/20261222T190415315871Z/etkin_937.tsv"
SPLIT = "P534 · TRAIN · 260 karar, 52 kayıp, 46 ek eşleşme ve 6.812 koruma"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P533" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 78 and len(rc["outputs"]) == 38
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P533 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P533 durumu")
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
              MAIN,PREV/"inceleme_260.tsv",PREV/"koruma_6812.tsv",RUN/"gelecek_373.tsv",RUN/"baslik_cifti_2.tsv",
              RUN/"bulunma_2.tsv",OLDER,PREV/"sag_komsu_28.tsv",RUN/"ayri_77.tsv",RUN/"eski_isaret_78.tsv",
              RUN/"kaynak_9.tsv",RUN/"kok_eksigi_2.tsv",RUN/"cogul_bas_14.tsv",RUN/"kayiplar.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P533 koşu izi")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


PARTS=("aynı değişim","farklı seçim","eşit kanıt")
TABLES={"etkin_5828":"etkin","odak_260":"odak","koruma_6812":"koruma","eski_6766":"eski koruma",
        "ortak_6812":"ortak koruma","kayip_52":"geri al","ortak_46":"yalnız ortak",
        "ekli_46":"yalnız ekli","diger_18":"diğer açık","odak_koruma_143":"odak koruma",
        "ayni_159":PARTS[0],"farkli_98":PARTS[1],"esit_3":PARTS[2],"sag_28":"sağ komşu",
        "puan_disi_18":"aday eksiği","gelecek_373":"önceki açık","eski_isaret_78":"eski işaret",
        "baslik_cifti_2":"soru çifti","risk_17":"risk","etiket_8":"inceleme","kaynak_9":"kaynak",
        "onceki_481":"önceki odak","diger_6669":"odak dışı koruma"}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "hedefler.tsv","kontroller.json","result.json","SONUC.md","tum_degisimler.tsv","acik_kalan.tsv",
         "kazanimlar.tsv","farkli_yanlis.tsv","odak_acik.tsv","geri_alinan.tsv","ek_eslesmeler.tsv")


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
    focus=prior(PREV/"inceleme_260.tsv",260)
    keep=prior(PREV/"koruma_6812.tsv",6812)
    left=hit("ek32")
    joint=hit("ek33")
    active=sub("etkin_5828",5828)
    gaps=sub("puan_disi_18",18)
    old_focus=sub("odak_481",481)
    old_open=sub("gelecek_373",373)
    future=set(index(table(OLDER)))|sub("ayri_77",77)
    signals={a for a in active if json.loads(main[a]["facts33"])["votes"]}
    agree={a for a in active if main[a]["ekli33"]==main[a]["ek33"]!=main[a]["ek32"]}
    diff={a for a in active if main[a]["ekli33"]!=main[a]["ek33"]}
    tied=sub("cakisan_yollar",3)
    require(len(main)==11613 and active=={a for a,r in main.items() if
            applicable(r["branch"],json.loads(r["ek32"]))} and keep==hit("ekli33")
            and left==sub("koruma_6766",6766) and len(joint)==6812,"P533 kararları")
    require(signals==focus==agree|diff|tied and len(agree)==159 and len(diff)==98 and
            not tied & (agree|diff) and focus==sub("degisimler",257)|tied and
            len({main[a]["raw"] for a in focus})==182,"P533 rakipler")
    groups={"etkin":active,"odak":focus,"koruma":keep,"ortak koruma":joint,"eski koruma":left,
            "etkin koruma":active&keep,"sabit koruma":keep-active,"odak koruma":focus&keep,
            "odak dışı koruma":keep-focus,"aday eksiği":gaps,"önceki odak":old_focus,
            "geri al":left-keep,"yalnız ortak":joint-keep,"yalnız ekli":keep-joint,
            "diğer açık":focus-keep-left-joint-gaps,"odak eksiği":focus&gaps,
            PARTS[0]:agree,PARTS[1]:diff,PARTS[2]:tied,
            "sağ komşu":prior(PREV/"sag_komsu_28.tsv",28),"önceki açık":old_open,
            "gelecek":future,"eski işaret":sub("eski_isaret_78",78),
            "soru çifti":sub("baslik_cifti_2",2),"inceleme":sub("etiket_8",8),"kaynak":sub("kaynak_9",9)}
    require(len(keep&active)==5375 and len(keep-active)==1437 and len(keep&focus)==143 and
            keep-focus==joint-focus==left-focus and len(keep-focus)==6669 and len(gaps&focus)==1 and
            len(keep-joint)==len(joint-keep)==46 and len(left-keep)==52 and left-keep<=agree and
            (joint^keep)<=diff and len(groups["diğer açık"])==18 and groups["sağ komşu"]<=focus and
            len(future)==1014 and old_open<=future and not active&future and
            all(main[a]["ekli33_state"]=="yanlış" for a in old_open),"P533 kontrol grupları")
    require(all(main[a]["ekli33_state"]==("doğru" if a in keep else "ölçülemedi" if a in gaps else "yanlış")
                for a in active),"P533 temel durumlar")
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"]
            and review["recommended_for_followup"]=="ekli33" and review["next_focus_size"]==260
            and review["next_protected"]==6812 and not review["labels_changed"] and not review["applied"]
            and set(review["new_losses"])==groups["geri al"] and
            review["next_focus_counts"]=={k:len(groups[k]) for k in PARTS},"P533 incelemesi")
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
    expected.update(focus=260,protected=6812,active_protected=5375,fixed_protected=1437,
                    focus_protected=143,outside_protected=6669,recover=52,extra=46,opposite=46,other_open=18,
                    focus_gap=1,agreed=159,different=98,ties=3,neighbors=28,previous_focus=481)
    return dict(phase="P534",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),baseline="ekli33",panels=list(PARTS))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P534.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P534", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P534", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P534 hazır. BASLAT.cmd ile başlatılır."))
    print("P534", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
