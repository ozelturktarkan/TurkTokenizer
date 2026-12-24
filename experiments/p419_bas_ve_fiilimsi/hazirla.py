"""Statik P418 kaynak denetimi ve P419 paket makbuzu. Deney modüllerini açmaz."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p418_tamlayan_tamlanan"
RUN = PREV / "runs/20261217T190407922926Z"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
PIN = "d0388be6a21318f19acd368510d5d686e8d3521704052087e4499efc8c622304"


def require(condition, name):
    if not condition:
        raise ValueError(name)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def rel(path):
    return path.relative_to(ROOT).as_posix()


def verify_previous():
    sources = {}
    def pin(path, expected):
        require(digest(path) == expected, rel(path))
        sources[rel(path)] = expected
    audit = PREV / "inceleme_makbuzu.json"
    pin(audit, PIN)
    review = read(audit)
    require(review["run"] == RUN.name, "P418 koşusu")
    pin(RUN / "receipt.json", review["receipt_sha256"])
    pin(PREV / "preparation.json", review["preparation_sha256"])
    prep = read(PREV / "preparation.json")
    receipt = read(RUN / "receipt.json")
    require(prep["a1_contract_id"] == receipt["a1_contract_id"] == A1
            and receipt["preparation"] == review["preparation_sha256"]
            and receipt["split"] == "Ana TRAIN" and receipt["applied"] is False, "P418 kapsamı")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (RUN, receipt["outputs"]), (PREV, review["outputs"])]:
        for file, expected in table.items():
            pin(base / file, expected)
    return sources


def groups():
    audit = read(PREV / "inceleme.json")
    pairs = audit["pairs"]
    rival = audit["single_blocker_multi_head"]
    mixed = audit["single_blocker_clause_mixed"]
    prior = audit["hypotheses"]
    strong = [p["head"] for p in pairs if p["scope"] == ["clause"] and p["head"] not in mixed]
    extra = [[p["owner"], p["head"]] for p in pairs if not p["recorded"]]
    outside = ["2.1.6122/2", "2.1.6122/3"]
    require([len(x) for x in (rival, mixed, prior, strong, extra)] == [7, 9, 5, 4, 12],
            "P418 izleme grupları")
    require(len(set(rival + mixed + prior + strong)) == 25 and len(set(map(tuple, extra))) == 12,
            "Grup çakışması")
    targets = read(RUN / "hedefler.json")
    require(len(targets) == 101 and len({(r["text"], r["token"]) for r in targets}) == 98,
            "Hedef tekilleştirme")
    with (RUN / "baglar.jsonl").open(encoding="utf8") as f:
        sentences = list(map(json.loads, f))
    edges = {(e["owner"], e["head"]): e for s in sentences for e in s["edges"]}
    require(len({s["sid"] for s in sentences}) == 97 and len(edges) == 196, "P418 bağlantıları")
    require(edges[tuple(outside)]["state"] == "hypothesis", "İlgeç karşı örneği")
    require(all(edges[tuple(pair)]["state"] == "blocked" for pair in extra), "Fazladan çiftler")
    for p in pairs:
        if p["head"] in rival + mixed:
            e = edges[p["owner"], p["head"]]
            field = "multiple_heads" if p["head"] in rival else "clause"
            require(e["state"] == "blocked" and e["scope"] == [field] and p["recorded"], p["head"])
    return dict(rival=rival, mixed=mixed, prior=prior, obligatory_marker=strong, extra=extra, outside=outside)


def build():
    sources = verify_previous()
    watch = groups()
    files = [HERE / n for n in ("__init__.py", "hazirla.py", "kapsam.py", "pilot.py", "kontrol.py",
                                "run.py", "BASLAT.cmd", "INCELEME.md", "README.md")]
    files.append(ROOT / "DEVAM-NOKTASI-P419.md")
    for file in files:
        if file.suffix == ".py":
            compile(ast.parse(file.read_text(encoding="utf8")), rel(file), "exec")
    meta = dict(phase="P419", a1_contract_id=A1, sources=sources, package={rel(p): digest(p) for p in files},
                source_run=RUN.name, split="Ana TRAIN", target_count=101, tracking=watch,
                production_changed=False, model_training=False, sealed_test_used=False, agent_draft=True)
    (HERE / "preparation.json").write_bytes((json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode())
    print("P419 statik paket", len(sources), "kaynak", len(files), "dosya", len(watch["rival"]), len(watch["mixed"]))


if __name__ == "__main__":
    build()
