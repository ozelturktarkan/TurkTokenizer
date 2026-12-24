"""P524 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p524_baglam_ve_kaynak.dosya import save


PREV = HERE.parent / "p523_kayip_ve_koruma"
RUN = PREV / "runs/20261222T155608336836Z"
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
PIN = "8c23c5db869dc75022dc10e7398a98ada3425a6b6acdd95a77ee93a936d0b7d1"
SPLIT = "P524 · TRAIN · 14 bağlam ve 1.022 koruma"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P523" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 49 and len(rc["outputs"]) == 16
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P523 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P523 durumu")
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
              PREV/"baglam_incelemesi_14.tsv",PREV/"ek_kalan_7.tsv",PREV/"kosul_farki_3.tsv",
              RUN/"odak_45.tsv",RUN/"koruma_991.tsv",RUN/"risk_17.tsv",RUN/"kaynak_incelemesi.tsv", RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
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
    """Yalnız hazırlıkta ve izler kapandıktan sonra kullanılır."""
    import json
    all_rows=index(table(RUN/"odak_45.tsv")+table(RUN/"koruma_991.tsv"))
    notes=table(PREV/"baglam_incelemesi_14.tsv")
    cards={r["adres"]:r for r in notes}
    unresolved=index(table(PREV/"ek_kalan_7.tsv"))
    dates={a for a,r in all_rows.items() if r["raw"] in {"tarihi","Tarihi","TARİHİ"}}
    require(len(cards)==len(notes)==14 and len(unresolved)==len(dates)==7 and
            cards.keys()==unresolved.keys()|dates and len(all_rows)==1036,"14 inceleme adresi")
    require(unresolved=={a:r for a,r in all_rows.items() if r["ek_state"]=="yanlış"} and
            index(table(PREV/"kosul_farki_3.tsv"))=={a:r for a,r in all_rows.items()
            if r["kanit"]!=r["ek"]},"P523 koşulları")
    keep={a for a in all_rows if a not in cards}
    require(len(keep)==1022 and all(all_rows[a]["kanit_state"]==all_rows[a]["ek_state"]=="doğru"
            and all_rows[a]["kanit"]==all_rows[a]["ek"] for a in keep),"1.022 karşılaştırma")
    for a,r in cards.items():
        b=all_rows[a]
        require(r["yazım"]==b["raw"] and r["bağlam"]==b["context"] and r["uygulandı"]=="0" and
                len(json.loads(r["aday_anahtarı"]))==4 and
                (r["kaynak"]==r["ajan_taslağı"])==(b["gold"]==r["aday_anahtarı"]),a+" taslak")
    return all_rows,cards,set(unresolved),dates,keep


def inputs():
    review=read(PREV/"kosu_incelemesi.json")
    result=read(RUN/"result.json")
    source=read(PREV/"hedefler.json")
    records,cards,unresolved,dates,keep=cohorts()
    disputed={a for a,c in cards.items() if records[a]["gold"]!=c["aday_anahtarı"]}
    require(review["run"]==RUN.name and review["totals"]==result["totals"] and
            review["recommended_for_followup"]=="kanit" and not review["labels_changed"]
            and not review["applied"] and review["agent_draft"] and set(review["next_review"])==cards.keys()
            and disputed==set(review["reference_disagreement_candidates"]) and
            len(disputed)==8 and len(disputed&dates)==4,"P523 inceleme grupları")
    old={a for a,r in records.items() if r["cohort"]=="koruma"}
    require(len(old)==991 and len(old&unresolved)==2 and len(old&keep)==989 and
            len(table(RUN/"kaynak_incelemesi.tsv"))==26,"Eski koruma")
    expected=dict(source["expected"],focus=14,protected=1022,former=22,previous_keep=991,
                  previous_focus=45,unresolved=7,dates=7,disputed=8,possessive_checks=3,adjective_checks=4,
                  previous_losses=2)
    return dict(phase="P524",previous_run=RUN.name,applied=False,branches=source["branches"],
                expected=expected,modes=["kanit","ek","ortak"])


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P524.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P524", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P524", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P524 hazır. BASLAT.cmd ile başlatılır."))
    print("P524", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
