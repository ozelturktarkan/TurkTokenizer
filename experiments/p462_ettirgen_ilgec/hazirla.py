"""P462 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p461_paylasilan_bas.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel, exclusions,
)
from experiments.p462_ettirgen_ilgec.dosya import save

PREV = HERE.parent / "p461_paylasilan_bas"
RUN = PREV / "runs/20261220T130752901738Z"
PIN = "32eb2003c70e8b1749419df621042741275a4c2becfd8210806193d65563034c"
SPLIT = "P462 · K18.2 · iki TRAIN bağlantısı ve P461’in beş bağlantısı"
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P461" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 55
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P461 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P461 durumu")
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
    return sources


def inputs():
    plan = read(PREV / "kosu_incelemesi.json")["next_proposal"]
    require(plan["phase"] == "P462" and plan["branches"] == ["K18.2"] and plan["role_only"]
            and not plan["experiment_started"], "P461 önerisi")
    data = read(PREV / "girdiler.json")
    records = {r["sid"]: r["units"] for r in lines(BASE)}
    units = {u["address"]: u for seq in records.values() for u in seq}
    old = {v["position"]: v for v in lines(RUN / "izler.jsonl")}
    require(len(old) == 1220 and len(units) == 1356 and len(records) == len(data) == 84 and
            all(data[s] == " ".join(u["raw"] for u in seq) for s, seq in records.items()) and
            all(v["kept"] == units[k]["keys"] and not v["applied"] for k, v in old.items()), "Sözcükler")
    blocked = exclusions() | {r["position"] for t in ("yazim", "aday_eksigi")
                              for r in read(P416 / ("kontrol_" + t + ".json"))["rows"]}
    require(len(blocked) == 109 and set(plan["protected_in_context"]) <= blocked, "Ayrı kontroller")
    links = {k: v["relation"] for k, v in old.items() if v["relation"]}
    items = {v["conjunction"]: v for v in plan["connections"]}
    keep = {v["conjunction"]: v for v in plan["prior_connections"]}
    neg = plan["separate_predicates"][2]["position"]
    count = plan["counted_control"][2]["position"]
    other = plan["other_conjunctions"]
    require(len(items) == 2 and len(keep) == 5 and len(other) == 30 and len(links) == 38
            and set(links) == set(items) | set(keep) | set(other) | {neg} and count not in links
            and set(keep) == set(plan["keep_matches"]) == {k for k, t in links.items() if t["branch"]}
            and len(plan["prior_triples"]) == 3 and len(plan["keep_317"]) == 2, "2 + 5 + 1 + 30")
    require(len(plan["prior_focus"]) == 11 and len(plan["prior_comparison"]) == 8 and
            set(plan["prior_focus"] + plan["prior_comparison"]) == {k for k, v in old.items() if v["assessment"]},
            "P460 karşılaştırması")
    for row in [*plan["connections"], *plan["prior_connections"],
                dict(positions=plan["separate_predicates"] + plan["counted_control"])]:
        for z in row["positions"]:
            k = z["position"]
            u = units[k]
            require(k not in blocked and u["raw"] == z["raw"] and u["complete"] and z["signature"]
                    and z["source"] in u["keys"] and z["candidates"] == len(u["keys"]), k)
    for k, item in items.items():
        sid, i = k.split("/")
        seq = records[sid]
        addresses = [z["position"] for z in item["positions"]]
        require([v["address"] for v in seq[int(i)-1:int(i)+3]] ==
                [item["left"], k, item["right"], item["head"]] and
                [v["address"] for v in seq if v["address"] in addresses] == addresses
                and all(v in addresses for v in (item["left"], k, item["right"], item["head"]))
                and links[k]["reason"] == "eylem_uyumsuz" and not links[k]["branch"], k)
        if "list_probe" in item:
            require(seq[int(i)-2]["raw"] == "," and seq[int(i)-3]["address"] == item["list_probe"]
                    and seq[int(i)-4]["address"] == item["possessor"], "Liste")
        else:
            require([v["address"] for v in seq[int(i)+3:int(i)+6]] == item["object_control"], "Nesne")
    surface = Counter(units[k]["raw"] for k in links)
    require(surface == {"veya": 20, "ve": 18}, "Bağlaç envanteri")
    return data, dict(plan, items=items, keep=keep, negative=neg, counted=count,
                      conjunctions=dict(surface), agent_draft=True, applied=False)


def build():
    sources = pinned()
    data, notes = inputs()
    started = (HERE / "LATEST_RUN.txt").exists()
    for name, obj in (("girdiler.json", data), ("hedefler.json", notes)):
        if started:
            require(read(HERE / name) == obj, "Başlamış koşunun verileri")
        else:
            save(HERE / name, obj)
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P462.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), traces=1220, targets=len(notes["items"]), keep=len(notes["keep"]),
               other=30, controls=2, target_records=len(notes["sentence_ids"]),
               conjunctions=notes["conjunctions"], prior_317=2, prior_focus=11, prior_comparison=8,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P462", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P462", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P462", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
