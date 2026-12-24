"""P477 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p463_yerel_bag.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel, exclusions,
)
from experiments.p477_ken_yargi_siniri.dosya import save

PREV = HERE.parent / "p476_ken_eylem_bagi"
RUN = PREV / "runs/20261220T170855167363Z"
PIN = "28bf1b6d5d39d8c7cc92f1eb630fdd483dada21592da5b267ff932efb96f87d1"
SPLIT = "P477 · -ken · 115 koruma, 5 kayıp, 18 diğer açık, 14 diğer bağ ve bir karşı örnek · TRAIN"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P476" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 39
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P476 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P476 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "girdiler.json", RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    return sources


def inputs():
    blocked = {r["position"] for key in ("yazim","aday_eksigi")
               for r in read(P416/("kontrol_"+key+".json"))["rows"]}
    docs = list(lines(RUN/"birimler.jsonl"))
    units = {u["address"]:u for doc in docs for u in doc["units"]}
    prior = {v["position"]:v["full"] for v in lines(RUN/"izler.jsonl")}
    require(len(docs)==182 and len(units)==3099 and len(blocked)==55 and not units.keys() & blocked, "Kapsam")
    require(len(prior)==2768 and set(prior)=={u["address"] for doc in docs[:153] for u in doc["units"]},
            "P476 birimleri")
    for k,v in prior.items():
        require(v["raw"]==units[k]["raw"] and v["kept"]==units[k]["keys"] and not v["applied"], k)
    prev = read(RUN/"result.json")
    review = read(PREV/"kosu_incelemesi.json")
    require(prev["totals"]==review["totals"] and review["open"]["questions"]==30, "P476 sonuçları")
    lost = set(review["lost"])
    items = {}
    for r in prev["rows"]+prev["controls"]:
        k = r["position"]
        v = prior[k]
        hit = bool(r["branch"] and v["branch"]==r["branch"] and v["anchor"]==r["anchor"])
        require(k not in items and hit==r["full"]["match"] and r["raw"]==v["raw"], k)
        if r["branch"]=="K12.1":
            group = "korunan" if hit else "kayıp" if r["old_match"] else "açık"
            require((group=="kayıp")==(k in lost) and (not hit)==(k in review["open_ken"]), k)
        else:
            group = "diğer" if r["branch"] else "karşı"
            require(hit==bool(r["branch"]) and (hit or not v["branch"]), k)
        items[k] = dict(position=k,raw=r["raw"],branch=r["branch"],anchor=r["anchor"],preferred=r["preferred"],
                        kind=r["kind"],group=group,old_match=hit,old_branch=v["branch"],old_anchor=v["anchor"])
    require(Counter(r["group"] for r in items.values())==
            {"korunan":115,"kayıp":5,"açık":18,"diğer":14,"karşı":1},"P476 tabanı")
    return dict(phase="P477",items=items,excluded=sorted(blocked),applied=False,experiment_started=False)


def build():
    sources = pinned()
    notes = inputs()
    started = (HERE/"LATEST_RUN.txt").exists()
    if started:
        require(read(HERE/"hedefler.json")==notes, "Başlamış koşunun verileri")
    else:
        save(HERE/"hedefler.json",notes)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P477.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=153, targets=138, comparison=14, negative=1, previous=115, open_count=23, regressions=5, extra_records=29,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P477", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag,manifest)
        save(HERE/"status.json", dict(phase="P477", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="P477 hazır. BASLAT.cmd ile başlatılır."))
    print("P477", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
