"""P499 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel,
)
from experiments.p499_tamlayan_ve_sayi.dosya import save

PREV = HERE.parent / "p498_eylem_adi_ve_bas"
RUN = PREV / "runs/20261220T223009838113Z"
PIN = "7896fa029d2d26998d11af21df4174175c8aa98e7db1fec979075761f1c91c81"
SPLIT = "P499 · K05.1–5 · TRAIN ve ayrı eski kontroller"
EDGES = ROOT / "experiments/p435_train_aday_denetimi/runs/20261218T022834536004Z/baglar.jsonl"
NUMBER = ROOT / "experiments/p457_ad_sahip_sayisi/runs/20261220T105547393363Z"
PERSON = ROOT / "experiments/p467_kisi_istek_iyelik/runs/20261220T150003524732Z"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md", "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P498" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 40
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P498 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P498 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock,BASE,RUN/"izler.jsonl",RUN/"baglar.jsonl",RUN/"result.json",PREV/"hedefler.json",
              P416/"ortak.py",P416/"kurallar.json",EDGES,NUMBER/"izler.jsonl",PERSON/"izler.jsonl",
              NUMBER.parents[1]/"hedefler.json",PERSON.parents[1]/"hedefler.json"):
        require(rel(f) in sources,rel(f))
    require(read(lock)["a1_contract_id"]==A1 and read(lock)["vocabulary_size"]==345127,"P21")
    return sources


def inputs():
    past=read(PREV/"hedefler.json")
    links=list(lines(RUN/"baglar.jsonl"))
    keys={tuple(v["positions"]) for v in links}
    count=sum(bool(v["plural"]) for v in links)
    numbers=past["anchors"]["457"]
    persons=[v["position"] for v in lines(PERSON/"izler.jsonl") if v.get("branch")=="K05.5"]
    excluded=past["excluded"]
    require(len(keys)==len(links)==3532 and count==423 and sum(len(v["plural"])for v in links)==1206
            and len(set(numbers))==7 and len(set(persons))==6 and len(set(excluded))==55
            and not set(numbers+persons).intersection(excluded),"K05 envanteri")
    return dict(phase="P499",previous_run=RUN.name,branches=["K05."+str(i) for i in range(1,6)],
                numbers=numbers,persons=persons,excluded=excluded,applied=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P499.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(links=3532,focus=423,other=3109,plural_pairs=1206,number=7,person=6,
               checks=len(labels),branches=5,excluded=55)
    manifest = dict(phase="P499", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P499", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P499 hazır. BASLAT.cmd ile başlatılır."))
    print("P499", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
