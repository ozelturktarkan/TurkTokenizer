"""P473 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p473_gecmis_ve_cati.dosya import save

PREV = HERE.parent / "p472_yuklem_niteleme"
RUN = PREV / "runs/20261220T160323784687Z"
PIN = "5ba309ccf957e04b1b0e9e33aacbfb73caed09bfdeb84999f501bf5bf4821cc4"
SPLIT = "P473 · Geçmiş ve çatı · 30 TRAIN ve on karşı örnek"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "koruma.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md",
         "girdiler.json", "hedefler.json")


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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P472" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 39
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P472 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P472 durumu")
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
    plan = read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P473" and not plan["experiment_started"],"P473")
    data,items = plan.pop("inputs"),plan["items"]
    blocked = {x["position"] for g in ("yazim","aday_eksigi") for x in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(blocked)==55 and set(plan["excluded"])==blocked,"P416 kontrolleri")
    require(len(items)==40 and len(data)==len({tuple(s) for s in data.values()})==40,"Metin sayısı")
    for k,v in items.items():
        sid,i = v["code"],v["index"]
        require(k==sid+"/"+str(i) and data[sid][i]==v["raw"] and all(data[sid]) and
                not {sid+"/"+str(j) for j in range(len(data[sid]))}.intersection(blocked),k)
        for a in (v["anchor"],v["actor"]):
            if a:
                s,j = a.split("/")
                require(s==sid and 0<=int(j)<len(data[s]),a)
        require((v["group"]=="ana")== (v["branch"] in plan["branches"]),k)
    require(Counter(v["branch"] for v in items.values())==
            {"K09.4":6,"K17.1":8,"K17.2":8,"K17.3":8,None:10},"Dal kapsamı")
    require(sum(v["past"] for v in items.values())==21 and
            sum(v["past"] and v["branch"]!="K09.4" for v in items.values())==15,"Geçmiş olaylar")
    old = read(RUN/"result.json")
    for flag,name,n in ((True,"preserve_472",31),(False,"recheck_472",3)):
        require(len(plan[name])==n and set(plan[name])=={v["position"] for v in old["rows"] if v["match"]==flag},name)
    require(len(plan["prior_controls"])==15,"Önceki kontrol grupları")
    return data,plan


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P473.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), targets=30, comparison=10, past=21, overlap=15, prior=49, distinct=30,
               branches=notes["branches"],
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P473", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P473", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P473", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
