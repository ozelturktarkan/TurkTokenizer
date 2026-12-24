"""P466 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p466_arayuz_baglari.dosya import save

PREV = HERE.parent / "p465_eylem_adi_tamlama"
RUN = PREV / "runs/20261220T143606166957Z"
PIN = "8bb2d210c7de55f3e4ce7392d14a3f3e5bf5739dc6747f25e1bac0e4a91f5ca2"
SPLIT = "P466 · K07.1–4 · 14 TRAIN hedefi, beş tıklama dışı kullanım ve bir ek ilgi bağı"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "izler.py",
         "kontrol.py", "olcum.py", "rapor.py", "kosu_denetimi.py", "README.md", "YONTEM.md",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P465" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 44
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P465 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P465 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", PREV / "dortlu_plan.json", RUN / "p451_izler.jsonl", P416 / "aileler.json", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    return sources


def inputs():
    import hashlib
    plan = read(PREV/"kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"]=="P466" and not plan["experiment_started"] and
            plan["packet"]==read(PREV/"dortlu_plan.json")["groups"][0], "P466 planı")
    archive, keys = {}, {}
    for n in (406,407,408,409,412):
        folder = next(HERE.parent.glob("p"+str(n)+"_*"))
        proof = read(folder/"receipt.json")
        for f in (folder/"inceleme.json",folder/"adaylar.jsonl"):
            require(proof["output_sha256"][rel(f)]==digest(f),rel(f))
        archive.update({r["position"]:r for r in read(folder/"inceleme.json")["rows"]})
        keys.update({r["position"]:sorted(set(r["keys"])) for r in lines(folder/"adaylar.jsonl")})
    blocked = {v["position"] for g in ("yazim","aday_eksigi") for v in read(P416/("kontrol_"+g+".json"))["rows"]}
    data, items = {}, {}
    for v in plan["items"]:
        k,sid,b = v["position"],v["sid"],v["anchor"]
        text = archive[k]["text"]
        raw = text.split(" ")
        require(k not in items and sid not in data and k.split("/")[0]==b.split("/")[0]==sid and
                not {sid+"/"+str(j) for j in range(len(raw))}.intersection(blocked),k)
        require(hashlib.sha256(text.encode("utf8")).hexdigest()==v["text_sha256"] and
                text[slice(*v["span"])]==v["name"] and raw[int(k.split("/")[1])]==v["raw"]
                and raw[int(b.split("/")[1])]==v["anchor_raw"] and len(keys[k])==v["candidate_count"]
                and (v["preferred"] in keys[k])==v["preferred_available"]
                and (v["source"] in keys[k])==v["source_available"], k)
        items[k] = dict(v, archived_keys=keys[k])
        data[sid] = text
    main = [v for v in items.values() if v["group"]=="ana"]
    require(Counter(v["branch"] for v in main)=={"K07.1":5,"K07.2":3,"K07.3":3,"K07.4":3}
            and Counter(v["group"] for v in items.values())=={"ana":14,"karsit":5,"ek":1}
            and len(set(data.values()))==18 and len({v["text_sha256"] for v in main})==12
            and len(blocked)==55, "Gruplar")
    return data, dict(plan, items=items, agent_draft=True)


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P466.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), targets=14, comparison=5, extra=1, distinct_main=12,
               branches=notes["branches"], archived_no_candidate=sum(v["candidate_count"]==0 for v in notes["items"].values()),
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P466", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P466", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P466", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
