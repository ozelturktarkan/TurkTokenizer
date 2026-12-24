"""P467 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p467_kisi_istek_iyelik.dosya import save

PREV = HERE.parent / "p466_arayuz_baglari"
RUN = PREV / "runs/20261220T144738732506Z"
PIN = "680a743f78506c7cc9184388557938b658b91a518ef0cd37cea8030728a733c8"
SPLIT = "P467 · K05.5 ve K09.1/2/5 · 30 ana konum ve ayrı kontroller"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "arayuz.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P466" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 29
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P466 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P466 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", BANK, RUN / "birimler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    return sources


BANK = HERE.parent/"p444_rakip_tamlayan"/"runs/20261218T173212437616Z"/"izler.jsonl"


def inputs():
    proposal = read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(proposal["phase"]=="P467" and not proposal["experiment_started"],"P467")
    source = {v["position"]:v for v in lines(HERE.parent/"p296_optative_archive"/"egitim.jsonl")}
    source.update({v["position"]:v for v in read(HERE.parent/"p403_bayani_bayanim_desen_kontrolu_archive"/"inceleme.json")["rows"]})
    cached = {v["id"]:v for v in lines(BANK)}
    blocked = {v["position"] for g in ("yazim","aday_eksigi") for v in read(P416/("kontrol_"+g+".json"))["rows"]}
    data, items = {}, {}
    for v in proposal["items"]:
        k,sid,i = v["position"],v["code"],v["index"]
        if v["phase"]=="P444":
            prev = cached[sid]
            require(prev["aligned"] and prev["trace"]["ready"] and not prev["trace"]["applied"],sid)
            words = prev["words"]
            require(set(v["preferred"])<=set(prev["units"][i]["keys"]),k)
        else:
            words = source[k]["text"].split(" ")
            require(sid+"/"+str(i)==k and all(words),k)
        require(words[i]==v["raw"] and k not in items and k not in blocked,k)
        require(sid not in data or data[sid]==words,sid)
        data[sid] = words
        items[k] = v
    require(len(items)==36 and len(data)==33 and len(blocked)==55 and
            Counter(v["branch"] for v in items.values() if v["group"]=="ana")==
            {"K05.5":6,"K09.1":17,"K09.2":5,"K09.5":2},"Dallar")
    require(Counter(v["group"] for v in items.values())=={"ana":30,"karsit":5,"ortuk":1},"Kontroller")
    require(len(proposal["preserve_466"])==12 and len(proposal["recheck_466"])==2,"P466")
    return data,dict(proposal,items=items,agent_draft=True)


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P467.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), targets=30, comparison=5, implicit=1, prior=20,
               branches=notes["branches"], archive=8,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P467", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P467", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P467", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
