"""P529 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p529_gelecek_obek_bagi.dosya import save


PREV = HERE.parent / "p528_gelecek_yol_denetimi"
RUN = PREV / "runs/20261222T180443265856Z"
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
PIN = "9f1f54622df80e255e80d1703bc21f4cd5445e2e02baf212d814073a44f56832"
SPLIT = "P529 · TRAIN · 455 uyuşmazlık, dört kaynak grubu ve 6.684 eşleşme"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P528" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 64 and len(rc["outputs"]) == 23
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P528 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P528 durumu")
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
              MAIN,PREV/"inceleme_15.tsv",PREV/"bulunma_2.tsv",PREV/"koruma_6684.tsv",PREV/"gelecek_455.tsv",
              RUN/"kaynak_9.tsv",RUN/"kok_eksigi_2.tsv",RUN/"cogul_bas_14.tsv",RUN/"kayiplar.tsv",
              RUN/"degisimler.tsv",RUN/"etiket_8.tsv",RUN/"risk_17.tsv",RUN/"celiski_100.tsv",RUN/"result.json",
              RUN/"izler.jsonl.gz",BASE/"girdiler.json",BASE.parents[1]/"hedefler.json",
              OBS/"izler.jsonl",FORM.parents[1]/"izler.py",FORM.parents[1]/"bag.py",
              BASE/"kisiler.tsv",STAGES[-1]/"koruma_1834.tsv",STAGES[-1]/"ana_2339.tsv"):
        require(rel(f) in sources,rel(f))
    require(meta["a1_contract_id"]==A1 and meta["vocabulary_size"]==345127,"P21")
    require(rc["checkpoint"]==digest(RUN/"tarama.json") and not proof["rerun"],"P528 koşu izi")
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
    """Adres listelerini yalnız hazırlık ve kayıtlı kararların ölçümü kullanır."""
    import json
    from experiments.p528_gelecek_yol_denetimi.hazirla import cohorts as previous
    old,history=previous()
    main=index(table(MAIN))
    require(old.keys()==main.keys(),"P527–P528 ana alan")
    def subset(file,n):
        data=index(table(file))
        require(len(data)==n and data.keys()<=main.keys() and
                all(all(r[k]==v for k,v in main[a].items() if k in r)
                    for a,r in data.items()),rel(file))
        return data
    focus=subset(PREV/"gelecek_455.tsv",455)
    keep=set(subset(PREV/"koruma_6684.tsv",6684))
    pair=set(subset(PREV/"bulunma_2.tsv",2))
    recent=set(subset(PREV/"inceleme_15.tsv",15))
    heads=set(subset(RUN/"cogul_bas_14.tsv",14))
    flags=set(subset(RUN/"kaynak_inceleme_14.tsv",14))
    losses=set(subset(RUN/"kayiplar.tsv",1))
    active=history["gelecek"]
    missing=history["eksik"]
    frozen=history["sabit hedef"]
    prior_lost=history["eski kayıp"]
    require(active=={a for a,r in old.items() if r["examined"]=="1"} and
            len(active)==1014 and len(missing)==2 and
            active==set(focus)|(keep&active)|missing and len(keep&active)==557 and
            keep=={a for a,r in main.items() if r["ek28_state"]=="doğru"} and
            set(focus)=={a for a in active if main[a]["ek28_state"]=="yanlış"}
            and all(main[a]["status"]=="root_gap" for a in missing),"P528 gelecek konumları")
    require(set(focus)==recent|frozen|prior_lost and len(frozen)==433 and
            recent==history["etkin"]-keep and heads==history["çoğul"] and
            heads-keep==prior_lost and flags==history["kaynak izleme"] and
            losses==pair-keep and pair<=history["etkin"] and len(pair&keep)==1 and
            all(main[a]["ek28"]!=main[a]["ek27"] and main[a]["ek28"]==main[a]["dar26"]
                and main[a]["reason"]=="İyelikli tamlayan ve bulunma hâlindeki baş" for a in pair),
            "Eski gruplar ve bulunma hâli")
    require({a for a,r in main.items() if r["ek28_state"]=="yanlış"}==
            set(focus)|history["kalan"]|history["inceleme"]|history["diğer eski"],"Dört daldaki yanlışlar")
    def family(r):
        if r["gold"] in json.loads(r["dar26"]):
            return "sıfat-fiil"
        groups={"finite":"çekimli","nominal":"adlaşmış","other":"farklı kök"}
        keys=[groups[k] for k,vs in json.loads(r["rivals27"]).items() if r["gold"] in vs]
        require(len(keys)==1,"Kaynak yolunun ailesi")
        return keys[0]
    require(all(family(main[a])==r["source_family"] and
            r["source_in_candidates"]==r["source_in_pool"]==r["source_permitted"]=="1"
            for a,r in focus.items()),"Önceki aday erişimi")
    groups={name:history[name] for name in ("çoğul","eski kayıp","çoğul koruma","eksik",
            "inceleme","kaynak","önceki eksik","kalan","diğer eski","sabit hedef","kaynak izleme")}
    groups.update({"etkin":active,"odak":set(focus),"koruma":keep,"etkin koruma":keep&active,
                   "sabit koruma":keep-active,"diğer ana":main.keys()-keep-active,"son açık":recent,
                   "bulunma":pair,"geri kazanım":losses,"eş kontrol":pair&keep})
    for label,n in (("çekimli",285),("adlaşmış",151),("farklı kök",18),("sıfat-fiil",1)):
        groups[label]={a for a,r in focus.items() if r["source_family"]==label}
        require(len(groups[label])==n,label)
    return main,groups


def inputs():
    main,groups=cohorts()
    review=read(PREV/"kosu_incelemesi.json")
    result=read(RUN/"result.json")
    require(review["run"]==RUN.name and review["totals"]==result["totals"] and
            review["recommended_for_followup"]=="ek28" and review["next_focus_size"]==455 and
            review["next_protected"]==6684 and not review["labels_changed"] and not review["applied"]
            and set(review["new_losses"])==groups["geri kazanım"] and
            set(review["posthoc_only"]["paired_rule"])==groups["bulunma"] and
            set(review["open_active"])==groups["son açık"],"P528 incelemesi")
    parts=[]
    for code in ("K02.2","K16.2","K04.2","K15.3"):
        ids={a for a,r in main.items() if r["branch"]==code}
        parts.append(dict(branch=code,linked_only=len(ids),focus=len(ids&groups["odak"]),
                          protected=len(ids&groups["koruma"]),active=len(ids&groups["etkin"])))
    require(sum(r["linked_only"] for r in parts)==11613 and len(groups["diğer eski"])==452 and
            len(groups["diğer ana"])==4472 and len(groups["sabit koruma"])==6127,"Ana ve sabit gruplar")
    expected=read(PREV/"hedefler.json")["expected"]
    for key in ("old_losses","wrong_moves"):
        del expected[key]
    expected.update(focus=455,finite=285,nominal=151,other_root=18,modifier=1,protected=6684,
                    active_protected=557,fixed_protected=6127,examined=1014,revised=117,
                    other_primary=4472,recent=15,locatives=2,recover=1,paired_control=1)
    return dict(phase="P529",previous_run=RUN.name,applied=False,branches=parts,expected=expected,
                modes=["ek28","kapali29","bag29","dar29","ek29"])


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P529.md", ROOT / "YOL-HARITASI-P500.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(**notes["expected"],checks=len(labels))
    manifest = dict(phase="P529", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P529", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P529 hazır. BASLAT.cmd ile başlatılır."))
    print("P529", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
