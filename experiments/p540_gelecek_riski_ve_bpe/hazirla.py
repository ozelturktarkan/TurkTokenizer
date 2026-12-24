"""P540 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p540_gelecek_riski_ve_bpe.dosya import save
from experiments.p540_gelecek_riski_ve_bpe.bag import MODES, POLICIES, BASE as REF



PREV = HERE.parent / "p539_karar_ve_erteleme"
RUN = PREV / "runs/20261222T232341950178Z"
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
PIN = "ee8d23a54a68ee36a4663dee6b6310694ac954dcf98331c91e0f94ca42e3240a"
SPLIT = "P540 · TRAIN · K16.2, 1.040 karar, dört grup ve 6.981 koruma"
FILES = ("__init__.py","BASLAT.cmd","run.py","dosya.py","hazirla.py","izler.py",
         "bag.py","kaynak.py","kontrol.py","olcum.py","rapor.py","kosu_denetimi.py","README.md","YONTEM.md",
         "hedefler.json","erteleme.py")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P539" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 90 and len(rc["outputs"]) == 48
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P539 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P539 durumu")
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
              MAIN,PREV/"inceleme_1040.tsv",PREV/"koruma_6981.tsv",PREV/"bpe_denetimi_651.tsv",
              PREV/"erteleme_yerel_15.tsv",RUN/"izler.jsonl.gz",RUN/"girdiler.json",
              RUN/"tarama.json",RUN/"result.json",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    mark=read(RUN/"tarama.json")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"]
            and mark["preparation"]==rc["preparation"] and mark["trace_sha256"]==rc["outputs"]["izler.jsonl.gz"]
            and mark["control_sha256"]==rc["outputs"]["girdiler.json"],"P539 tamamlanmış kayıt")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


PARTS=("sıfat-fiil önerisi ve çekimli gelecek kaynağı","sıfat-fiil önerisi ve adlaşmış kaynak",
       "diğer uyuşmazlık","koruma")
TABLES={"odak_1040":"odak","etkin_1043":"etkin","koruma_6981":"tüm koruma","cekimli_241":PARTS[0],
        "adlasmis_110":PARTS[1],"diger_28":PARTS[2],"etkin_koruma_661":PARTS[3],"sabit_koruma_6320":"sabit koruma",
        "puan_disi_3":"aday eksiği","coklu_152":"çoklu kontrol","gelecek_373":"önceki açık","ek_acik_6":"ek açık",
        "onceki_odak_59":"önceki odak","kazanim_15":"önceki kazanım","kaynak_kuskusu_152":"kaynak şüphesi",
        "kaynak_yorumu_4":"yeni kaynak yorumu","risk_17":"risk","diger_acik_272":"diğer açık"}
SIZES={"focus":"odak","protected":"tüm koruma","active_protected":PARTS[3],"fixed_protected":"sabit koruma",
       "active_gaps":"aday eksiği","active40":"etkin","prior_open":"önceki açık","extra_open":"ek açık",
       "finite_group":PARTS[0],"nominal_group":PARTS[1],"other_group":PARTS[2],"future_multi":"çoklu kontrol"}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "hedefler.tsv","kontroller.json","result.json","SONUC.md","tum_degisimler.tsv","acik_kalan.tsv",
         "kazanimlar.tsv","farkli_yanlis.tsv","odak_disi_degisimler.tsv","aday_denetimi_1040.tsv",
         "erteleme.tsv","erteleme_adresleri.tsv","tek_uyusmazliklar.tsv","tek_puan_disi.tsv","risk_ozeti.tsv",
         "kaynak_incelemesi.tsv")


def cohorts():
    """Önceki kaynak tablosu yalnız hazırlık ve kapanmış izlerin ölçümünde açılır."""
    import json
    from collections import Counter
    main=index(table(MAIN))
    focus=index(table(PREV/"inceleme_1040.tsv"))
    keep=index(table(PREV/"koruma_6981.tsv"))
    for rows in (focus,keep):
        require(rows.keys()<=main.keys() and all(all(rows[a][k]==v for k,v in main[a].items())
                                                for a in rows),"P539 adres ve satır")
    state=lambda s:{a for a,r in main.items() if r["ek39_state"]==s}
    good,bad=state("doğru"),state("yanlış")
    branch={a for a,r in main.items() if r["branch"]=="K16.2"}
    active=branch & (good|bad|state("ölçülemedi"))
    gaps=active-state("doğru")-bad
    selected=set(focus)
    require(len(main)==11613 and len(good)==6981 and good==keep.keys() and len(bad)==651
            and len(branch)==1195 and len(active)==1043 and selected==active-gaps and len(gaps)==3
            and len(selected)==1040 and len(selected&good)==661 and len(good-active)==6320
            and branch-active==branch&state("çoklu") and all(main[a]["status"]=="multiple" for a in selected),
            "K16.2 tek öneriler")
    def role(key):
        root,pos,events,end=json.loads(key)
        tags={e[0] for e in events}
        return end,("PART_FUT" if "PART_FUT" in tags else "TAM_FUT" if "TAM_FUT" in tags else "")
    groups={g:set() for g in PARTS}
    for a,b in focus.items():
        cur=role(json.loads(b[REF])[0])
        target=role(b["gold"])
        part=3 if a in good else 0 if cur==("ADJ","PART_FUT") and target==("VERB","TAM_FUT") else (
             1 if cur==("ADJ","PART_FUT") and target==("NOUN","PART_FUT") else 2)
        require(b["review_group"]==PARTS[part] and (a in good)==(json.loads(b[REF])==[b["gold"]]),a)
        groups[PARTS[part]].add(a)
    require([len(g) for g in groups.values()]==[241,110,28,661],"Dört grup")
    def prior(name,n):
        z=index(table(RUN/(name+".tsv")))
        require(len(z)==n and z.keys()<=main.keys(),name)
        return set(z)
    older=prior("gelecek_373",373)
    require(older<=bad&selected,"Geçmiş gelecek kararları")
    groups.update({"odak":selected,"etkin":active,"aday eksiği":gaps,"çoklu kontrol":branch-active,
        "tüm koruma":good,"sabit koruma":good-active,"önceki açık":older,"ek açık":(bad&selected)-older,
        "önceki odak":prior("odak_59",59),"önceki kazanım":prior("kazanimlar",15),
        "kaynak şüphesi":prior("kaynak_kuskusu_152",152),"yeni kaynak yorumu":prior("kaynak_yorumu_4",4),
        "risk":prior("risk_17",17),"diğer açık":bad-branch})
    require(set(groups)==set(TABLES.values()) and all(len(groups[g])==int(k.rsplit("_",1)[1])
            for k,g in TABLES.items()),"P540 tablo boyutları")
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"]
            and review["recommended_for_followup"]==review["next_reference"]==REF and review["next_focus_size"]==1040
            and review["next_protected"]==6981 and not review["labels_changed"] and not review["applied"]
            and all(set(review["next_address_groups"][k])==groups[k] for k in PARTS)
            and review["next_focus_counts"]=={k:len(groups[k]) for k in PARTS},"P539 incelemesi")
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
    return dict(phase="P540",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),baseline=REF,panels=list(PARTS),policies=list(POLICIES))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P540.md", ROOT / "YOL-HARITASI-P500.md"]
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
    manifest = dict(phase="P540", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P540", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P540 hazır. BASLAT.cmd ile başlatılır."))
    print("P540", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
