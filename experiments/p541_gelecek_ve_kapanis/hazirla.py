"""P541 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p541_gelecek_ve_kapanis.dosya import save
from experiments.p541_gelecek_ve_kapanis.bag import MODES, BASE as REF



PREV = HERE.parent / "p540_gelecek_riski_ve_bpe"
RUN = PREV / "runs/20261223T000234701658Z"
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
PIN = "adac17c2452be382e41ebb0f932781da9c20fd747f8712b1b0a2dfef2d82a09f"
SPLIT = "P541 · TRAIN · K16.2, 146 karar, dört grup, 6.981 koruma ve genel kapanış"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
         "bag.py","kaynak.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
         "hedefler.json","kapanis.py")


# Geçmiş tablolar yalnız kapanışta okunur. Sürümler P540 zincirinden sabittir.
HISTORY={
    "cards":ROOT/"experiments/p416_ortak_morfolojik_kurallar_archive/summary.json",
    "signals":OBS/"isaretler_98.tsv",
    "novel":HERE.parent/"p503_gorulmeyen_ve_karar/runs/20261220T234405008211Z/gruplar.tsv",
    "dictionary":HERE.parent/"p505_tdk_toplu_denetim/kosu_incelemesi.json",
    "lexical":HERE.parent/"p509_tdk_ad_denetimi/kosu_incelemesi.json",
    "owner":HERE.parent/"p513_iyelik_bag_kaniti/kosu_incelemesi.json",
    "guards":HERE.parent/"p519_obek_yuklem_bagi/kosu_incelemesi.json",
    "news":HERE.parent/"p200_fresh_docs/SONUC.md",
    "hybrid":HERE.parent/"p201_ufak_hybrid/SONUC.md",
    "branches":HERE.parent/"p520_yinelemeli_denetim/envanter_62.tsv",
    "votes":HERE.parent/"p520_yinelemeli_denetim/runs/20261222T003228266107Z/dallar_18.tsv",
    "early":HERE.parent/"p521_dort_dal_uyumu/runs/20261222T130521180288Z/ana_11613.tsv",
    "policy":ROOT/"EGITIM-KARARI-P503.md",
}

def pinned():
    sources = {}
    def pin(f, h):
        require(f.resolve().is_relative_to(ROOT) and digest(f) == h, rel(f))
        sources[rel(f)] = h
    pin(HISTORY["news"],"529fd84c85466edbc42577f3ec200e91e5a9502c31dc64fd348de0db3bc14e98")
    pin(HISTORY["hybrid"],"9fe40f1ad3ba74a11ef7b1b9254681c4c9fff0a7a93c9d1ca5b06f73468f6297")
    note = PREV / "kosu_inceleme_makbuzu.json"
    pin(note, PIN)
    proof = read(note)
    pin(RUN / "receipt.json", proof["receipt_sha256"])
    pin(PREV / "preparation.json", proof["preparation_sha256"])
    prep, rc = read(PREV / "preparation.json"), read(RUN / "receipt.json")
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P540" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 82 and len(rc["outputs"]) == 43
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P540 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P540 durumu")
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
              MAIN,PREV/"inceleme_146.tsv",PREV/"koruma_6981.tsv",PREV/"karsilastirma_894.tsv",
              *HISTORY.values(),RUN/"izler.jsonl.gz",RUN/"girdiler.json",
              RUN/"tarama.json",RUN/"result.json",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    mark=read(RUN/"tarama.json")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"]
            and mark["preparation"]==rc["preparation"] and mark["trace_sha256"]==rc["outputs"]["izler.jsonl.gz"]
            and mark["control_sha256"]==rc["outputs"]["girdiler.json"],"P540 tamamlanmış kayıt")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


PARTS=("ortak kayıp","ortak kazanım","farklı yanlış","güçlü niteleme incelemesi")
TABLES={"odak_146":"odak","etkin_1043":"etkin","koruma_6981":"tüm koruma","eski_kayip_40":PARTS[0],
        "eski_kazanim_5":PARTS[1],"eski_farkli_1":PARTS[2],"niteleme_100":PARTS[3],
        "karsilastirma_894":"karşılaştırma","sabit_koruma_6941":"odak dışı koruma",
        "aday_eksigi_3":"aday eksiği","coklu_152":"çoklu kontrol","gelecek_1040":"puanlı gelecek",
        "dis_koruma_6320":"diğer dallarda koruma","karsilastirma_koruma_621":"karşılaştırma koruması",
        "onceki_odak_59":"P539 odak","kazanim_15":"P539 kazanım","kaynak_kuskusu_152":"kaynak şüphesi",
        "kaynak_yorumu_4":"yeni kaynak yorumu","risk_17":"risk","diger_acik_272":"diğer açık"}
SIZES={"focus":"odak","protected":"tüm koruma","active_protected":PARTS[0],"fixed_protected":"odak dışı koruma",
       "active_gaps":"aday eksiği","active40":"etkin","prior_wins":PARTS[1],"prior_other":PARTS[2],
       "source_review":PARTS[3],"comparison40":"karşılaştırma","future_scored":"puanlı gelecek",
       "future_multi":"çoklu kontrol","other_protected":"diğer dallarda koruma","panel_protected":"karşılaştırma koruması"}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "hedefler.tsv","kontroller.json","result.json","SONUC.md","tum_degisimler.tsv","acik_kalan.tsv",
         "kazanimlar.tsv","farkli_yanlis.tsv","odak_disi_degisimler.tsv","aday_denetimi_1040.tsv",
         "yol_146.tsv","tek_uyusmazliklar.tsv","tek_puan_disi.tsv","risk_ozeti.tsv","pencereler_144.tsv",
         "kaynak_incelemesi.tsv","gecisler.tsv","dal_denetimi_62.tsv","isaret_denetimi_98.tsv",
         "kapanis.json","KAPANIS.md")


def cohorts():
    """P540 çizelgeleri yalnız hazırlık ve kapatılmış izlerin ölçümü içindir."""
    import json
    main=index(table(MAIN))
    def load(f,n):
        rows=index(table(f))
        require(len(rows)==n and rows.keys()<=main.keys() and
                all(all(row[k]==v for k,v in main[a].items()) for a,row in rows.items()),rel(f))
        return rows
    def prior(name,n):
        return set(load(RUN/(name+".tsv"),n))
    labels=load(PREV/"inceleme_146.tsv",146)
    focus=set(labels)
    control=set(load(PREV/"karsilastirma_894.tsv",894))
    good=set(load(PREV/"koruma_6981.tsv",6981))
    state=lambda k,s:{a for a,b in main.items() if b[k+"_state"]==s}
    bad=state(REF,"yanlış")
    branch={a for a,b in main.items() if b["branch"]=="K16.2"}
    scored=branch&(good|bad)
    active=branch-state(REF,"çoklu")
    gaps=active-scored
    changed={a for a,b in main.items() if b[REF]!=b["ek40"]}
    flagged=set(index(table(RUN/"kaynak_incelemesi.tsv")))
    groups=dict(zip(PARTS,(good-state("ek40","doğru"),state("ek40","doğru")-good,
                 changed&bad&state("ek40","yanlış"),flagged),strict=True))
    require(len(main)==11613 and good==state(REF,"doğru") and len(bad)==651 and len(branch)==1195
            and focus.isdisjoint(control) and scored==focus|control and len(active)==1043 and len(gaps)==3
            and changed<=focus and len(changed)==46 and flagged<=bad and changed.isdisjoint(flagged)
            and set.union(*groups.values())==focus and all(labels[a]["review_group"]==name
                for name,addresses in groups.items() for a in addresses)
            and len({main[a]["context"] for a in focus})==144 and len({main[a]["raw"] for a in focus})==119
            and all(main[a]["status"]=="multiple" for a in scored),"K16.2 P540 grupları")
    groups.update({"odak":focus,"etkin":active,"aday eksiği":gaps,"çoklu kontrol":branch-active,
        "tüm koruma":good,"odak dışı koruma":good-focus,"karşılaştırma":control,
        "puanlı gelecek":scored,"diğer dallarda koruma":good-branch,"karşılaştırma koruması":good&control,
        "P539 odak":prior("onceki_odak_59",59),"P539 kazanım":prior("kazanim_15",15),
        "kaynak şüphesi":prior("kaynak_kuskusu_152",152),"yeni kaynak yorumu":prior("kaynak_yorumu_4",4),
        "risk":prior("risk_17",17),"diğer açık":bad-branch})
    require(set(groups)==set(TABLES.values()) and all(len(groups[g])==int(k.rsplit("_",1)[1])
            for k,g in TABLES.items()),"P541 tablo boyutları")
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"]
            and review["recommended_for_followup"]==review["next_reference"]==REF and review["next_focus_size"]==146
            and review["next_protected"]==6981 and not review["labels_changed"] and not review["applied"]
            and all(set(review["next_address_groups"][k])==groups[k] for k in PARTS)
            and review["next_focus_counts"]=={k:len(groups[k]) for k in PARTS},"P540 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["tüm koruma"]),active=len(ids&groups["etkin"])))
    source=read(PREV/"hedefler.json")["expected"]
    keys=("sentences tokens eligible present gap outside primary comparison conflicts overlap persons "
          "adverbs matched_panel risks lost_multi union baseline_active prior_examined future records revised "
          "examined prior_scope previous_changes previous_focus").split()
    expected={key:source[key] for key in keys}
    expected.update({key:len(groups[g]) for key,g in SIZES.items()})
    return dict(phase="P541",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),baseline=REF,panels=list(PARTS),closure=True)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P541.md", ROOT / "YOL-HARITASI-P500.md"]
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
    manifest = dict(phase="P541", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    refresh = not started or read(tag) != manifest
    if started and refresh:
        # Yalnız arşivlenmiş, tarama öncesi duran ilk P541 hazırlığını yenile.
        old = "741b5aa63ec12296855434399941c94f1332356fefadf7f686c716fe85b9f759"
        archive = HERE / "revisions/r0.zip"
        name = (HERE/"LATEST_RUN.txt").read_text(encoding="utf8").strip()
        run = HERE/"runs"/name
        require(name=="20261223T005721294969Z" and not (HERE/"LATEST_COMPLETE.txt").exists()
                and digest(tag)==old and read(tag)["sources"]==sources
                and digest(archive)=="d62387f24a59c69de7dbd75de02002564f77920aa068cdde3d0633407d4d1100"
                and {p.name for p in run.iterdir()}=={"run.log","run.json","status.json"}
                and read(run/"run.json")["preparation"]==old, "Başlamış koşunun hazırlığı değiştirilemez")
        status = read(run/"status.json")
        require(status==read(HERE/"status.json") and status["state"]=="FAILED"
                and status["preparation"]==old and status["message"]=="Kişi desteği olmadan",
                "İlk koşunun durumu")
    if refresh:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P541", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P541 hazır. BASLAT.cmd ile başlatılır."))
    print("P541", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
