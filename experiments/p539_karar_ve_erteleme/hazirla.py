"""P539 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p539_karar_ve_erteleme.dosya import save
from experiments.p539_karar_ve_erteleme.bag import MODES, PARTS, REFERENCES, BASE as REF
from experiments.p533_kok_tur_ve_hal.bag import applicable


PREV = HERE.parent / "p538_dort_grup_kaynak_denetimi"
RUN = PREV / "runs/20261222T225603178064Z"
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
PIN = "d4a07ae5db8cd8cf075cc85a7bc81762dcd03ebacce5eb77ab18b6d46d842f63"
SPLIT = "P539 · TRAIN · 59 karar, dört grup ve 6.966 koruma"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P538" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 89 and len(rc["outputs"]) == 47
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P538 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P538 durumu")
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
              MAIN,PREV/"inceleme_59.tsv",PREV/"koruma_6966.tsv",PREV/"genis_farki_26.tsv",
              PREV/"baglam_kontrol_9.tsv",RUN/"izler.jsonl.gz",RUN/"girdiler.json",
              RUN/"tarama.json",RUN/"result.json",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    mark=read(RUN/"tarama.json")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"]
            and mark["preparation"]==rc["preparation"] and mark["trace_sha256"]==rc["outputs"]["izler.jsonl.gz"]
            and mark["control_sha256"]==rc["outputs"]["girdiler.json"],"P538 tamamlanmış kayıt")
    return sources


def table(file):
    import csv
    with file.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def index(rows):
    result={r["address"]:r for r in rows}
    require(len(result)==len(rows),"Adres tekrarı")
    return result


TABLES={"etkin_5828":"etkin","odak_59":"odak","koruma_6966":"koruma",
        "ortak_kazanim_31":PARTS[0],"ortak_kayip_2":PARTS[1],
        "genis_ek_kazanim_15":PARTS[2],"genis_ek_kayip_11":PARTS[3],
        "eski_odak_310":"önceki odak","genis_farki_26":"geniş fark",
        "eski_kazanim_19":"önceki kazanım","ek_kazanim_16":"ek kazanım",
        "kaynak_kontrol_6":"eski kontrol","kaynak_kuskusu_152":"kaynak şüphesi",
        "baglam_kontrol_9":"bağlam kontrolü","kaynak_yorumu_4":"yeni kaynak yorumu",
        "puan_disi_18":"aday eksiği","gelecek_373":"önceki açık","baslik_cifti_2":"soru çifti",
        "risk_17":"risk","etkin_koruma_5529":"etkin koruma","sabit_koruma_1437":"sabit koruma",
        "diger_acik_385":"diğer açık","odak_disi_acik_264":"etkin dış kontrol"}
SIZES={"focus":"odak","protected":"koruma","title_pair":"soru çifti","prior_open":"önceki açık",
       "active_gaps":"aday eksiği","active_protected":"etkin koruma","fixed_protected":"sabit koruma",
       "focus38":"önceki odak","gains37":"önceki kazanım","extra36":"ek kazanım","prior_controls":"eski kontrol",
       "source_questions":"kaynak şüphesi","controls38":"bağlam kontrolü","questions38":"yeni kaynak yorumu",
       "other_open":"diğer açık","remaining_active":"etkin dış kontrol","wide_difference":"geniş fark",
       "wins38":PARTS[0],"losses38":PARTS[1],"extra38":PARTS[2],"risks38":PARTS[3]}
OUTPUTS=("izler.jsonl.gz","girdiler.json","kosullar.tsv","dallar.tsv","ana_11613.tsv",
         *(k+".tsv" for k in TABLES),"celiski_100.tsv","degisimler.tsv","kayiplar.tsv","gerekceler.tsv",
         "hedefler.tsv","kontroller.json","result.json","SONUC.md","tum_degisimler.tsv","acik_kalan.tsv",
         "kazanimlar.tsv","farkli_yanlis.tsv","odak_acik.tsv","aday_denetimi_59.tsv",
         "odak_disi_degisimler.tsv","yol_ozeti.tsv","erteleme.tsv","erteleme_adresleri.tsv","tek_uyusmazliklar.tsv","tek_puan_disi.tsv")


def cohorts():
    """Sabit adresler yalnız hazırlık, kayıt doğrulama ve kaynak ölçümü içindir."""
    import json
    main=index(table(MAIN))
    def prior(file,n):
        rows=index(table(file))
        require(len(rows)==n and rows.keys()<=main.keys() and all(
            all(r[k]==v for k,v in main[a].items()) for a,r in rows.items()),rel(file))
        return set(rows)
    def sub(name,n):
        return prior(RUN/(name+".tsv"),n)
    def hit(k):
        return {a for a,r in main.items() if r[k+"_state"]=="doğru"}
    focus=prior(PREV/"inceleme_59.tsv",59)
    keep=prior(PREV/"koruma_6966.tsv",6966)
    diff=prior(PREV/"genis_farki_26.tsv",26)
    notes=prior(PREV/"baglam_kontrol_9.tsv",9)
    labels=index(table(PREV/"inceleme_59.tsv"))
    questions={a for a,b in labels.items() if b["review_role38"]=="kaynak şüphesi"}
    active=sub("etkin_5828",5828)
    gaps=sub("puan_disi_18",18)
    wrong={a for a,b in main.items() if b[REF+"_state"]=="yanlış"}
    old,wide=hit("ek37"),hit("genis38")
    require(len(main)==11613 and keep==hit(REF) and len(keep&active)==5529 and len(keep-active)==1437
            and len(wrong)==666 and len(wrong&active)==281 and not keep&gaps
            and active=={a for a,r in main.items() if applicable(r["branch"],json.loads(r[REF]))}
            and active==(active&keep)|(wrong&active)|gaps
            and all(main[a][REF+"_state"]=="ölçülemedi" for a in gaps)
            and len(old)==6937 and len(wide)==6970 and len(keep|wide|old)==6983,"P538 kapsamı")
    require(focus=={a for a,b in main.items() if b["ek37"]!=b["genis38"]} and focus<=active
            and diff=={a for a,b in main.items() if b[REF]!=b["genis38"]}
            and all(b[REF] in (b["ek37"],b["genis38"]) for b in main.values())
            and len(focus&keep)==42 and len(focus&wrong)==17 and len({b["raw"] for b in labels.values()})==47
            and all(b["status"]=="multiple" for b in labels.values()) and questions<=notes<=focus
            and len(questions)==4,"P538 karar alanı")
    groups={"etkin":active,"odak":focus,"koruma":keep,"etkin koruma":active&keep,"sabit koruma":keep-active,
            "aday eksiği":gaps,"önceki odak":sub("odak_310",310),"önceki kazanım":sub("eski_kazanim_19",19),
            "ek kazanım":sub("ek_kazanim_16",16),"önceki açık":sub("gelecek_373",373),
            "soru çifti":sub("baslik_cifti_2",2),"eski kontrol":sub("kaynak_kontrol_6",6),
            "kaynak şüphesi":sub("kaynak_kuskusu_152",152),"bağlam kontrolü":notes,"yeni kaynak yorumu":questions,
            "diğer açık":wrong-active,"geniş fark":diff,"etkin dış kontrol":(wrong&active)-focus}
    for group,ids in zip(PARTS,(keep-old,old-keep,wide-keep,(keep-wide))):
        groups[group]=ids
        require(ids=={a for a,b in labels.items() if b["review_group"]==group},group)
    require([len(groups[k]) for k in PARTS]==[31,2,15,11] and focus==set.union(*(groups[k] for k in PARTS))
            and diff==groups[PARTS[2]]|groups[PARTS[3]] and groups["ek kazanım"]<=groups["önceki kazanım"]<=keep
            and groups["önceki açık"]<=groups["diğer açık"] and not groups["soru çifti"]&active
            and groups["kaynak şüphesi"]<=groups["etkin dış kontrol"]
            and groups[PARTS[1]]==sub("kayiplar",2) and groups[PARTS[0]]==sub("kazanimlar",31),"P538 grupları")
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    require(review["run"]==RUN.name and review["totals"]==read(RUN/"result.json")["totals"]
            and review["recommended_for_followup"]==review["next_reference"]==REF and review["next_focus_size"]==59
            and review["next_protected"]==6966 and not review["labels_changed"] and not review["applied"]
            and set(review["context_controls"])==groups["bağlam kontrolü"]
            and set(review["source_questions"])==groups["yeni kaynak yorumu"]
            and all(set(review["next_address_groups"][k])==groups[k] for k in PARTS)
            and review["next_focus_counts"]=={k:len(groups[k]) for k in PARTS},"P538 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    require([z["focus"] for z in parts]==[43,0,16,0],"K02.2 ve K04.2")
    source=read(PREV/"hedefler.json")["expected"]
    keys=("sentences tokens eligible present gap outside primary comparison conflicts overlap persons "
          "adverbs matched_panel risks lost_multi union baseline_active prior_examined future records revised "
          "examined prior_scope previous_changes previous_focus").split()
    expected={key:source[key] for key in keys}
    expected.update({key:len(groups[g]) for key,g in SIZES.items()})
    return dict(phase="P539",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=list(MODES),baseline=REF,panels=list(PARTS))


def check_fixture_fields(tests, rules):
    """Kararların okuduğu işaretler yapay örneklerde de varsayılan değer almalı."""
    flags=next(n for n in ast.walk(tests) if isinstance(n,ast.FunctionDef) and n.name=="flags")
    defaults={kw.arg for node in ast.walk(flags) if isinstance(node,ast.Call)
              and isinstance(node.func,ast.Name) and node.func.id=="dict" for kw in node.keywords if kw.arg}
    needed={node.slice.value for node in ast.walk(rules) if isinstance(node,ast.Subscript)
            and isinstance(node.value,ast.Name) and node.value.id=="f"
            and isinstance(node.slice,ast.Constant) and isinstance(node.slice.value,str)}
    require(needed and not needed-defaults,
            "Yapay örneklerde eksik bağlam alanları: "+", ".join(sorted(needed-defaults)))


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P539.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    check_fixture_fields(tree,ast.parse((HERE / "bag.py").read_text(encoding="utf8")))
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id in {"check","rejects"}]
    require(all(n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str)
                for n in calls), "Sabit sınama adı bekleniyor")
    labels = [n.args[0].value for n in calls]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P539", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P539", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P539 hazır. BASLAT.cmd ile başlatılır."))
    print("P539", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
