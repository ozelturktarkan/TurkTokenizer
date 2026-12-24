"""P497 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
import csv
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel,
)
from experiments.p497_ortak_dal_denetimi.dosya import save

PREV = HERE.parent / "p496_kalan_yollar"
RUN = PREV / "runs/20261220T220311156450Z"
PIN = "00df5cf36aa8e279045104b1cf23a8b1089b4ffeb34791155428025f374caa7a"
SPLIT = "P497 · 26 eski dal ve P496 · TRAIN ve ayrı CALIB kontrolü"
ANCHORS = ROOT / "experiments/p475_toplu_dal_denetimi_archive/eski_adresler.tsv"
BRANCHES = ROOT / "experiments/p494_ken_son_etiket/dallar_62.tsv"
OPEN = BRANCHES.with_name("acik_6.tsv")
SOURCES = {
    441: ROOT / "experiments/p441_ad_zamir_ayrimi/runs/20261218T164107372462Z",
    445: ROOT / "experiments/p445_niteleyici_ad/runs/20261218T175505612691Z",
    447: ROOT / "experiments/p447_eylem_basi/runs/20261218T191319468626Z",
    448: ROOT / "experiments/p448_genis_zaman_ikileme/runs/20261218T192910592753Z",
    449: ROOT / "experiments/p449_ikileme_yargi/runs/20261218T201429749668Z",
    450: ROOT / "experiments/p450_maksizin_eylem/runs/20261218T203436860797Z",
    451: ROOT / "experiments/p451_eylem_adi_emir/runs/20261218T205334757193Z",
    452: ROOT / "experiments/p452_fiil_tabani/runs/20261218T211104421840Z",
    453: ROOT / "experiments/p453_arac_adi/runs/20261218T213114182817Z",
    454: ROOT / "experiments/p454_arac_baglami/runs/20261218T214534258307Z",
    455: ROOT / "experiments/p455_iyelik_belirtme/runs/20261218T215938675069Z",
    456: ROOT / "experiments/p456_nesne_hali/runs/20261218T222331570743Z",
    457: ROOT / "experiments/p457_ad_sahip_sayisi/runs/20261220T105547393363Z",
    458: ROOT / "experiments/p458_belirtisiz_tamlama/runs/20261220T111240358710Z",
    459: ROOT / "experiments/p459_sifat_tamlama/runs/20261220T114001970992Z",
    462: ROOT / "experiments/p462_ettirgen_ilgec/runs/20261220T132623634442Z",
    463: ROOT / "experiments/p463_yerel_bag/runs/20261220T134227856428Z",
    464: ROOT / "experiments/p464_eylem_adi_yerel_bag/runs/20261220T141457510903Z",
    465: ROOT / "experiments/p465_eylem_adi_tamlama/runs/20261220T143606166957Z",
}
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "kayit.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md", "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P496" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 38
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P496 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P496 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, RUN/"izler.jsonl", RUN/"result.json", PREV/"hedefler.json",
              PREV/"kalan_10.tsv", PREV/"adres_12.tsv", ANCHORS, BRANCHES, OPEN,
              P416/"ortak.py", P416/"kurallar.json", P416/"kontrol_yazim.json", P416/"kontrol_aday_eksigi.json"):
        require(rel(f) in sources,rel(f))
    for i,folder in SOURCES.items():
        require(rel(folder/("train.jsonl" if i==441 else "izler.jsonl")) in sources,folder.name)
        if i in (445,447,448,450,451):
            name="beklentiler.json" if i<449 else "hedefler.json"
            require(rel(folder.parents[1]/name) in sources,name)
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


def table(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))


def inputs():
    results=read(RUN/"result.json")
    t=results["totals"]["context"]
    require((t["addresses"]["one"],t["addresses"]["multi"],t["main"]["source_lost"],
             t["main"]["prior_lost"],t["traces"]["proposed"])==(283,10,0,0,346),"P496")
    index=table(ANCHORS)
    anchors={}
    for row in index:
        anchors.setdefault(row["kaynak"],[]).append(row["adres"])
    focus={pos for rows in anchors.values() for pos in rows}
    old=[b["dal"] for b in table(BRANCHES) if not b["paket"]]
    excluded=read(PREV/"hedefler.json")["excluded"]
    require(len(index)==539 and len(focus)==310 and len(set(old))==26 and
            len(set(excluded))==55 and not focus.intersection(excluded),"Eski kapsam")
    return dict(phase="P497",previous_run=RUN.name,anchors=anchors,branches=old,
                excluded=excluded,open=[r["adres"] for r in table(OPEN)],applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P497.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(traces=6887,addresses=5966,questions=389,paired=24,proposals=293,one=283,multi=10,
               held=60,old_branches=26,other_branches=36,old_anchors=310,archived=539,links=3532,checks=len(labels))
    manifest = dict(phase="P497", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P497", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P497 hazır. BASLAT.cmd ile başlatılır."))
    print("P497", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
