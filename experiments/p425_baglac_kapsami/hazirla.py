"""P425 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p424_train_kapsam"
RUN = PREV / "runs/20261217T231946693232Z"
PIN = "027f9b8e81da0deb16ee9e4ba869b50d3396ee547620e0a0b760ac2e1d1f08cf"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "Ana TRAIN · P424 eşgüdüm engeli ve ayrı kontroller"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(file, data):
    (HERE / file).write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode())


def require(ok, label):
    if not ok:
        raise ValueError(label)


def rel(path):
    return path.relative_to(ROOT).as_posix()


def previous():
    sources = {}
    def pin(path, expected):
        require(digest(path) == expected, rel(path))
        sources[rel(path)] = expected
    note = PREV / "kosu_inceleme_makbuzu.json"
    pin(note, PIN)
    audit = read(note)
    pin(RUN / "receipt.json", audit["receipt_sha256"])
    pin(PREV / "preparation.json", audit["preparation_sha256"])
    prep = read(PREV / "preparation.json")
    receipt = read(RUN / "receipt.json")
    require(audit["run"] == RUN.name and receipt["preparation"] == audit["preparation_sha256"]
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P424")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


def lines(path):
    with path.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


def address(sid, e):
    return (f"{sid}/{e['i']}", f"{sid}/{e['j']}")


def build():
    sources = previous()
    audit = read(PREV / "kosu_incelemesi.json")
    reopened = {tuple(v["address"]) for v in audit["reopened"]}
    previous_hold, = [tuple(r["addresses"]) for r in lines(RUN / "adaylar.jsonl") if r["stop"] == "held"]
    controls = reopened | {previous_hold}
    selected, slots, sids, signatures, docs = set(), set(), set(), set(), set()
    bundle = []
    for row in lines(RUN / "tarama.jsonl"):
        sid = row["sid"]
        targets, guards = [], []
        for e in row["edges"]:
            k = address(sid, e)
            if e["remaining"] == ["coordination"]:
                require(k not in selected and e["rf"] == e["ek"] == "blocked", k)
                selected.add(k)
                slots.add((row["signature"], *e["slot"]))
                sids.add(sid)
                signatures.add(row["signature"])
                docs.add(row["document"])
                targets.append(list(k))
            if k in controls:
                guards.append(list(k))
        if targets or guards:
            bundle.append(dict(sid=sid, targets=targets, controls=guards))
    expected = audit["coordination_only"]
    stats = dict(n=len(selected), unique=len(slots), sentences=len(sids),
                 contents=len(signatures), documents=len(docs))
    require(all(expected[k] == v for k, v in stats.items()) and stats["n"] == 1845, "P424 kapsamı")
    require(len(reopened) == 23 and not selected.intersection(controls) and
            {tuple(k) for row in bundle for k in row["controls"]} == controls, "Ayrı kontroller")
    write("adresler.json", bundle)
    inventory = dict(target=stats, selected_sentences=len(bundle), reopened=len(reopened),
                     held=list(previous_hold), local=expected["local"])
    files = [HERE / n for n in ("__init__.py", "hazirla.py", "esgudum.py", "incele.py",
                "rapor.py", "kontrol.py", "run.py", "BASLAT.cmd", "README.md", "YONTEM.md",
                "adresler.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P425.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P425", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P425", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
