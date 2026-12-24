"""P464 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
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
from experiments.p464_eylem_adi_yerel_bag.dosya import save

PREV = HERE.parent / "p463_yerel_bag"
RUN = PREV / "runs/20261220T134227856428Z"
PIN = "743f2c4d149e4850fcafa2e7800ca3c25e0565e3116cfc8af93cef9f55abda14"
P451 = HERE.parent / "p451_eylem_adi_emir"
REF = P451 / "runs/20261218T205334757193Z"
SPLIT = "P464 · K08 ve K18.1 · sekiz TRAIN konumu ve ayrı P451 kontrolleri"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P463" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 54
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P463 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P463 durumu")
    for folder, table in ((ROOT, prep["sources"]), (ROOT, prep["package"]), (RUN, rc["outputs"]),
                          (ROOT, proof["additional_sources"]), (PREV, proof["outputs"])):
        for name, h in table.items():
            pin(folder / name, h)
    lock = ROOT / "releases/p21-stable/lock.json"
    for f in (lock, BASE, PREV / "bag.py", PREV / "hazirla.py", PREV / "kosu_incelemesi.json",
              PREV / "dallar.tsv", RUN / "izler.jsonl", RUN / "kontroller.json", RUN / "tarama.json",
              P416 / "kurallar.json", P416 / "ortak.py", P416 / "kontrol_yazim.json",
              P416 / "kontrol_aday_eksigi.json"):
        require(rel(f) in sources, rel(f))
    require(read(lock)["a1_contract_id"] == A1 and read(lock)["vocabulary_size"] == 345127, "P21")
    for f in (P451/"girdiler.json", P451/"bag.py", REF/"receipt.json", REF/"izler.jsonl", REF/"result.json"):
        require(rel(f) in sources, rel(f))
    require(read(REF/"receipt.json")["a1_contract_id"] == A1, "P451 sözleşmesi")
    return sources


def inputs():
    plan = read(PREV / "kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"] == "P464" and plan["branches"] == ["K08.1","K08.2","K08.3","K18.1"]
            and not plan["experiment_started"], "P463 önerisi")
    data = read(PREV / "girdiler.json")
    records = {r["sid"]: r["units"] for r in lines(BASE)}
    units = {u["address"]: u for seq in records.values() for u in seq}
    old = {v["position"]: v for v in lines(RUN / "izler.jsonl")}
    require(len(old) == 1220 and len(units) == 1356 and len(records) == len(data) == 84 and
            all(data[s] == " ".join(u["raw"] for u in seq) for s, seq in records.items()) and
            all(v["kept"] == units[k]["keys"] and not v["applied"] for k, v in old.items()), "Sözcükler")
    blocked = exclusions() | {r["position"] for t in ("yazim", "aday_eksigi")
                              for r in read(P416 / ("kontrol_" + t + ".json"))["rows"]}
    require(len(blocked) == 109, "Ayrı kontroller")
    items = {r["position"]:r for r in plan["items"]}
    changes = read(RUN/"karsilastirma.json")
    require(len(items)==8 and set(items)==set(changes["extra_changes"])
            and len(plan["unavailable"])==2 and len(plan["exact_source"])==6
            and set(items)==set(plan["unavailable"])|set(plan["exact_source"])
            and Counter(r["raw"] for r in items.values())==plan["forms"]
            and len(plan["sentence_ids"])==7, "Sekiz konum")
    for k,r in items.items():
        require(k not in blocked and r["anchor"] in {z["position"] for z in r["positions"]}
                and r["context"]==" ".join(z["raw"] for z in r["positions"])
                and r["added_causative_key"] in r["imperative"]
                and r["added_causative_key"] in old[k]["polarity"]["after"]
                and r["nominal"] and set(r["nominal"]+r["imperative"])<=set(units[k]["keys"]), k)
        for z in [r, *r["positions"]]:
            a = z["position"]
            v = units[a]
            require(a not in blocked and v["complete"] and z["raw"]==v["raw"]
                    and z["signature"]==r["signature"] and z["candidates"]==len(v["keys"])
                    and (z["source"] in v["keys"])==z["source_available"]==(a not in plan["unavailable"]), a)
        require(r["score_exact_source"]==r["source_available"] and
                (r["source"] in r["nominal"] if r["source_available"] else r["raw"]=="kapatma"), k)
    require(len(plan["keep_shared"])==7 and {k:v["shared"] for k,v in old.items() if v["shared"]}==plan["keep_shared"]
            and len(plan["keep_local"])==5 and all(old[k]["local"]==v for k,v in plan["keep_local"].items())
            and len(plan["prior_negative_items"])==6 and all(z["source"] in old[k]["polarity"]["after"]
            for k,z in plan["prior_negative_items"].items()), "P463 koruması")
    extra = plan["extra_local"]
    require(old[extra["modifier"]]["local"]==extra["prior"] and
            set([extra["head"],extra["peer"]])<=set(items), "Ek yerel öneri")
    ref = plan["prior_451"]
    require(REF.name==ref["run"] and digest(REF/"receipt.json")==ref["receipt_sha256"],"P451 makbuzu")
    bank = {x["code"]:x for x in lines(REF/"izler.jsonl")}
    raw = read(P451/"girdiler.json")
    source = read(REF/"result.json")
    require(len(raw)==len(bank)==59 and raw.keys()==bank.keys()
            and len(source["rows"])==33 and len(source["controls"])==16
            and {r["code"]:r["question"]["role"] for r in source["rows"]}==ref["roles"]
            and {r["code"]:r["question"]["role"] for r in source["controls"]}==ref["designs"]
            and not (set(items)&{r["question"]["position"]for r in source["rows"]}), "P451 grupları")
    for code, entry in bank.items():
        require(all(raw[code]["text"][u["start"]:u["end"]]==u["raw"] for u in entry["units"]), code)
    return data, dict(plan,items=items,agent_draft=True,applied=False)


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P464.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), traces=1220, targets=len(notes["items"]), exact_source=len(notes["exact_source"]),
               unavailable=len(notes["unavailable"]), forms=notes["forms"], sentences=len(notes["sentence_ids"]),
               prior_shared=7, prior_local=5, negative_paths=6, prior_451=33, designs=16, docs_451=59,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P464", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P464", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P464", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
