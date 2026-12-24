"""P468 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p468_zaman_eylem_zinciri.dosya import save

PREV = HERE.parent / "p467_kisi_istek_iyelik"
RUN = PREV / "runs/20261220T150003524732Z"
PIN = "01d4078ef39df7c8885b5c3a12ab473b17c74fd213155fe0d58dbc24837c2976"
SPLIT = "P468 · K12 ve K14 · 152 TRAIN konumu ve ayrı kontroller"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P467" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 27
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P467 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P467 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", LEDGER, RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    return sources


LEDGER = HERE.parent/"p435_train_aday_denetimi"/"runs/20261218T022834536004Z"/"konumlar.jsonl.gz"


def inputs():
    import gzip
    import json
    plan = read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P468" and not plan["experiment_started"],"P468")
    items = plan["items"]
    data = {}
    for n in (340,357,358,359):
        folder = next(HERE.parent.glob(f"p{n}_*"))
        for v in read(folder/"inceleme.json")["rows"]:
            if v["position"] in items:
                data[v["sid"]] = v["text"].split(" ")
    missing = {r["code"] for r in items.values()}-data.keys()
    require(len(missing)==10,"P435 bağlamları")
    with gzip.open(LEDGER,"rt",encoding="utf8") as f:
        for line in f:
            sid = line.split('"',4)[3].split("/")[0]
            if sid not in missing:
                continue
            z = json.loads(line)
            seq = data.setdefault(sid,[])
            require(z["address"]==sid+"/"+str(len(seq)) and z["role"]=="ranker_fit",sid)
            seq.append(z["raw"])
            if z["address"] in items:
                require(z["gold_key"]==items[z["address"]]["source"],z["address"])
    blocked = {x["position"] for g in ("yazim","aday_eksigi") for x in read(P416/("kontrol_"+g+".json"))["rows"]}
    require(len(blocked)==55 and set(plan["excluded"])<=blocked,"P416 kontrolleri")
    require(len(data)==len(items)==153 and len({tuple(s) for s in data.values()})==150,"Metin sayısı")
    for k,v in items.items():
        sid,i = v["code"],v["index"]
        require(k==sid+"/"+str(i) and data[sid][i]==v["raw"] and all(data[sid]) and
                not {sid+"/"+str(j) for j in range(len(data[sid]))}.intersection(blocked),k)
        if v["anchor"]:
            s,j = v["anchor"].split("/")
            require((s==sid and int(j)<len(data[s])) or (s!=sid and v["kind"]=="next_record"),k)
    require(Counter(v["branch"] for v in items.values())==
            {"K12.1":138,"K12.2":5,"K14.1":6,"K14.2":3,None:1},"Dal kapsamı")
    require(len(plan["preserve_467"])==28 and len(plan["recheck_467"])==2,"P467 koruma")
    return data,dict(plan,agent_draft=True)


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P468.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), targets=152, comparison=1, prior=36, distinct=149,
               branches=notes["branches"],
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P468", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P468", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P468", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
