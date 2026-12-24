"""Yalnız kayıt ve paket bütünlüğünü denetler. P420 çıkarımını çağırmaz."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / "p418_tamlayan_tamlanan"
OLD = BASE / "runs/20261217T190407922926Z"
PREV = HERE.parent / "p419_bas_ve_fiilimsi"
RUN = PREV / "runs/20261217T191611886176Z"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PIN = "12b35ccf599457003dcd10e183930e88c058ed49c0afc960a8b66546dabff9ba"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def records(path):
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            yield json.loads(line)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def previous():
    sources = {}
    def pin(path, expected):
        require(digest(path) == expected, rel(path))
        sources[rel(path)] = expected
    pin(PREV / "kosu_inceleme_makbuzu.json", PIN)
    audit = read(PREV / "kosu_inceleme_makbuzu.json")
    pin(RUN / "receipt.json", audit["receipt_sha256"])
    pin(PREV / "preparation.json", audit["preparation_sha256"])
    receipt = read(RUN / "receipt.json")
    prep = read(PREV / "preparation.json")
    require(audit["run"] == RUN.name and prep["source_run"] == receipt["source_run"] == OLD.name
            and prep["a1_contract_id"] == receipt["a1_contract_id"] == A1
            and receipt["preparation"] == audit["preparation_sha256"] and receipt["split"] == "Ana TRAIN"
            and receipt["applied"] is False and receipt["checks"] == 25, "P419 kimliği")
    for folder, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                          (RUN, receipt["outputs"]), (PREV, audit["outputs"])]:
        for key, value in table.items():
            pin(folder / key, value)
    return sources


def inventory():
    old = {s["sid"]: s for s in records(OLD / "baglar.jsonl")}
    new = {s["sid"]: s for s in records(RUN / "baglar.jsonl")}
    require(old.keys() == new.keys() and len(old) == 97, "Cümleler")
    words = {f"{r['sid']}/{i}": raw for r in read(BASE / "metinler.json") for i, raw in enumerate(r["words"])}
    cache = {v["raw"]: set(v["candidate_keys"]) for v in read(BASE / "onbellek.json")}
    held = read(HERE.parent / "p417_baglam_isaretleri_archive/summary.json")["controls"]
    require(len(held["spelling"]) == 3 and len(held["no_native_path"]) == 52
            and set(words).isdisjoint(held["spelling"] + held["no_native_path"]), "55 kontrol")
    all_pairs, live = set(), set()
    for sid, row in new.items():
        original = {(e["owner"], e["head"]): e for e in old[sid]["edges"]}
        require(len(original) == len(old[sid]["edges"]) == len(row["edges"]), sid)
        for e in row["edges"]:
            pair = e["owner"], e["head"]
            require(pair in original and pair not in all_pairs, str(pair))
            src = original[pair]
            require(e["between"] == src["between"] and not e["applied"] and not e["evidence"], str(pair))
            require(all(a in cache[words[pair[0]]] and b in cache[words[pair[1]]]
                        for a, b in src["support_pairs"]), str(pair))
            require(set(map(tuple, e["joint_nonfinite_free"])) <= set(map(tuple, src["support_pairs"])), str(pair))
            all_pairs.add(pair)
            if e["modes"]["RF"]["state"] == "hypothesis":
                live.add(pair)
    audit = read(PREV / "kosu_incelemesi.json")
    tracked = {(e["owner"], e["head"]) for e in audit["target_hypotheses"]}
    outer = {(e["owner"], e["head"]): e["agent_draft"] for e in audit["outside_hypotheses"]}
    require(len(all_pairs) == 196 and len(tracked) == 22 and len(outer) == 10
            and len(live) == 32 and live == tracked.union(outer), "P419 varsayımları")
    rows = read(RUN / "hedefler.json")
    require(len(rows) == 101 and len({(r["text"], r["token"]) for r in rows}) == 98, "Kapsam")
    require(sum(v == "misleading" for v in outer.values()) == 3 and
            sum(v == "unresolved" for v in outer.values()) == 1, "İzleme grubu")
    return dict(sentences=len(old), pairs=len(all_pairs), targets=len(rows), previous=len(live),
                tracked=len(tracked), outside=len(outer), blocked=len(all_pairs)-len(live))


def build():
    sources = previous()
    scope = inventory()
    paths = [HERE / f for f in ("__init__.py", "hazirla.py", "uyum.py", "kontrol.py", "pilot.py",
                                 "run.py", "BASLAT.cmd", "README.md", "INCELEME.md")]
    paths.append(ROOT / "DEVAM-NOKTASI-P420.md")
    for path in paths:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf8")), rel(path), "exec")
    meta = dict(phase="P420", split="Ana TRAIN", source_run=RUN.name, a1_contract_id=A1,
                sources=sources, package={rel(p): digest(p) for p in paths}, inventory=scope,
                agent_draft=True, production_changed=False, model_training=False, sealed_test_used=False)
    (HERE / "preparation.json").write_bytes((json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode())
    print("P420 statik paket", len(sources), "kaynak", len(paths), "dosya", scope)


if __name__ == "__main__":
    build()
