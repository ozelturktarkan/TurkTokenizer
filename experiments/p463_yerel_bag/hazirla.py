"""P463 hazırlığı. Yalnız kayıt, sözdizimi ve girdi yapısı denetlenir."""
import ast
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if not __package__:
    sys.path.insert(0, str(ROOT))
from experiments.p462_ettirgen_ilgec.hazirla import (
    A1, BASE, P416, read, lines, require, digest, rel, exclusions,
)
from experiments.p463_yerel_bag.dosya import save

PREV = HERE.parent / "p462_ettirgen_ilgec"
RUN = PREV / "runs/20261220T132623634442Z"
PIN = "8dfb384bcb4cea276b8bca98a54077b5f33cc84cc0f4117bd9a80946df7455c3"
SPLIT = "P463 · K18.1 · beş TRAIN konumu, altı olumsuz fiil ve yedi K18.2 bağlantısı"
FILES = ("__init__.py", "BASLAT.cmd", "run.py", "dosya.py", "hazirla.py", "bag.py", "paylasilan.py", "izler.py",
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
    require(proof["phase"] == prep["phase"] == rc["phase"] == "P462" and proof["run"] == RUN.name
            and rc["preparation"] == proof["preparation_sha256"] and rc["checks"] == 51
            and rc["a1_contract_id"] == prep["a1_contract_id"] == A1 and not proof["applied"]
            and not any(rc[n] for n in ("training_applied", "calibration_applied", "production_changed",
                                        "sealed_test_used", "applied")), "P462 makbuzu")
    status = read(PREV / "status.json")
    require(status["state"] == "COMPLETE" and status["run"] == "runs/" + RUN.name and
            (PREV / "LATEST_COMPLETE.txt").read_text(encoding="utf8").strip() == RUN.name, "P462 durumu")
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
    require(plan["phase"] == "P463" and plan["branches"] == ["K18.1"] and plan["role_only"]
            and not plan["experiment_started"], "P462 önerisi")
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
    gate = next(r for r in read(P416 / "kurallar.json")["rules"] if r["id"] == "K18")["branches"][0]
    require(not gate["match"] and set(gate["requires"]) == {"yan_cumle_siniri","yerel_bas_tek"}, "K18.1")
    original = (PREV / "bag.py").read_text(encoding="utf8")
    corrected = original.replace("P462", "P463").replace('("NEG",)', '("POLARITY_NEG",)')
    require(original.count('("NEG",)') == 1 and
            (HERE / "paylasilan.py").read_text(encoding="utf8") == corrected, "K18.2 değişiklik sınırı")
    links = {k: v["relation"] for k, v in old.items() if v["relation"]}
    items = {v["modifier"]: v for v in plan["connections"]}
    pairs = [*plan["connections"], plan["negative_control"]]
    joins = {q["conjunction"] for q in pairs}
    neg = plan["separate_predicates"][2]["position"]
    count = plan["counted_control"][2]["position"]
    keep = plan["keep_shared"]
    remaining = plan["other_conjunctions"]
    require(len(items) == 5 and len(joins) == 6 and len(keep) == 7 and len(remaining) == 24
            and len(links) == 38 and set(links) == joins | set(keep) | set(remaining) | {neg}
            and count not in links and set(keep) == set(plan["keep_matches"])
            and keep == {k:v["shared"] for k,v in old.items() if v["shared"]}
            and len(plan["prior_triples"]) == 5 and len(plan["keep_317"]) == 2, "5 + 1 + 7 + 24 + 1")
    require(len(plan["prior_focus"]) == 11 and len(plan["prior_comparison"]) == 8 and
            set(plan["prior_focus"] + plan["prior_comparison"]) == {k for k,v in old.items() if v["assessment"]},
            "P460 koruması")
    for row in [*pairs, *plan["prior_connections"],
                dict(positions=plan["separate_predicates"] + plan["counted_control"])]:
        for z in row["positions"]:
            k = z["position"]
            u = units[k]
            require(k not in blocked and u["raw"] == z["raw"] and u["complete"] and z["signature"]
                    and z["source"] in u["keys"] and z["candidates"] == len(u["keys"]), k)
    for r in pairs:
        addresses = [v["position"] for v in r["positions"]]
        require([u["address"] for u in records[r["sid"]] if u["address"] in addresses] == addresses
                and set([r["conjunction"], *r["heads"]]) <= set(addresses)
                and units[r["conjunction"]]["raw"] == "veya", r["sid"])
        if "modifier" in r:
            require(r["modifier"] in addresses and r["side"] in ("sol", "sağ")
                    and r["local_head"] == r["heads"][int(r["side"] == "sağ")], r["modifier"])
    negatives = plan["negative_paths"]["source_positions"]
    meta = {z["position"]:z for r in pairs for z in r["positions"]}
    require(len(set(negatives)) == len(negatives) == 6 and all(k in meta and
            "POLARITY_NEG" in meta[k]["source"] and "VOICE_CAUS" in meta[k]["source"] for k in negatives),
            "Olumsuz çekimler")
    repeats = [k for k,v in old.items() if v["raw"].lower() == "yeniden"]
    require(len(repeats) == 16 and set(items) <= set(repeats)
            and Counter(r["raw"] for r in items.values()) == plan["patterns"]
            and sorted(plan["patterns"].values()) == [1,2,2], "Yeniden envanteri")
    surface = Counter(units[k]["raw"] for k in links)
    require(surface == {"veya": 20, "ve": 18}, "Bağlaç envanteri")
    return data, dict(plan, items=items, negative=neg, counted=count, repeats=len(repeats),
                      other_repeats=sorted(set(repeats)-set(items)), negative_items={k:meta[k] for k in negatives},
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
    files = [HERE / f for f in FILES] + [ROOT / "DEVAM-NOKTASI-P463.md"]
    for f in files:
        if f.suffix == ".py":
            compile(f.read_text(encoding="utf8"), rel(f), "exec")
    tree = ast.parse((HERE / "kontrol.py").read_text(encoding="utf8"))
    labels = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
              and isinstance(n.func, ast.Name) and n.func.id == "check"]
    require(len(labels) == len(set(labels)) and labels, "Sınama adları")
    inv = dict(records=len(data), traces=1220, targets=len(notes["items"]), patterns=len(notes["patterns"]),
               repeats=notes["repeats"], prior_links=len(notes["keep_shared"]), negative_paths=6,
               conjunctions=notes["conjunctions"], prior_317=2, prior_focus=11, prior_comparison=8,
               checks=len(labels), cache=read(PREV / "preparation.json")["inventory"]["cache"])
    manifest = dict(phase="P463", split=SPLIT, source_run=RUN.name, a1_contract_id=A1, inventory=inv,
                    sources=sources, package={rel(f): digest(f) for f in files}, agent_draft=True,
                    model_training=False, production_changed=False, training_applied=False,
                    calibration_applied=False, sealed_test_used=False, applied=False)
    tag = HERE / "preparation.json"
    if started:
        require(read(tag) == manifest, "Başlamış koşunun hazırlığı değiştirilemez")
    else:
        save(tag, manifest)
        save(HERE / "status.json", dict(phase="P463", state="READY", experiment_started=False,
             preparation=digest(tag), run=None, message="Paket hazır. Kullanıcı BASLAT.cmd ile başlatacak."))
    print("P463", inv, len(sources), "kaynak", len(files), "paket dosyası")


if __name__ == "__main__":
    build()
