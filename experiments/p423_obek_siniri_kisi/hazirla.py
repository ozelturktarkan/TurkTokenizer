"""P423 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p422_belirtisiz_tamlama"
RUN = PREV / "runs/20261217T212415857061Z"
PIN = "0033196f1a7bd022d32626da4fe11a95cf160eaa9d0941d346df65ae5868d750"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P422 kayıtları, TRAIN bağlam genişletmesi ve kurma karşılaştırmalar"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P422")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


TRAIN = "results_architecture_p15/repaired-train.jsonl.gz"
P418 = HERE.parent / "p418_tamlayan_tamlanan"


def materials(sources):
    src = list(map(json.loads, (RUN / "baglar.jsonl").read_text(encoding="utf8").splitlines()))
    links = [r for r in src if r["modes"]]
    probes = [r for r in src if r["modes"] is None]
    require(len(links) == 201 and len(probes) == 5, "P422 kapsamı")
    short, = [r for r in probes if r["sid"] == "2.1.3367"]
    require(TRAIN in sources and short["start"] == 0, "TRAIN konumu")
    with gzip.open(ROOT / TRAIN, "rb") as f:
        record = next(json.loads(line) for line in f if b"2.1.3367" in line
                      and json.loads(line)["id"] == short["sid"])
    words = [t["raw"] for t in record["tokens"]]
    end = words.index(",")
    require(short["words"] == words[:end-1] and words[end-1] == "isterseniz", "TRAIN kesiti")
    # İlk virgülde kes. Geri kalan cümlenin yüklemlerini kullanma.
    prefix = short["words"][:-1]
    cases = {"T+": dict(source="TRAIN", words=words[:end], sid=short["sid"], start=0, end=end)}
    for label, tail in (("T3", "denetlemek isterse"), ("F3", "denetliyor"),
                        ("F2", "denetleyin"), ("GEN", "denetler")):
        cases[label] = dict(source="kurma", words=prefix + tail.split())
    cases["TEK"] = dict(source="kurma", words=prefix[:3]+["denetleyin"])
    write("kesitler.json", cases)
    wanted = {w for case in cases.values() for w in case["words"]} - read(PREV / "onbellek.json").keys()
    # P21 fark kaydı P11 satırının yerini alır. Yalnız aynı yazım kullanılabilir.
    rows = {}
    headers = tuple(('{"raw":' + json.dumps(w, ensure_ascii=False) + ',').encode() for w in wanted)
    for origin, name in [("P11", "results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"),
                         ("P21", "results_architecture_p21/candidate-delta.jsonl.gz")]:
        require(name in sources, name)
        with gzip.open(ROOT / name, "rb") as f:
            for i, line in enumerate(f, 1):
                if line.startswith(b'{"raw":"') and not line.startswith(headers) and b'\\' not in line[:28]:
                    continue
                v = json.loads(line)
                raw = v["raw"]
                if raw not in wanted:
                    continue
                keys = sorted({x["key"] for x in v["paths"]})
                require(isinstance(v["search_complete"], bool) and
                        all(len(json.loads(k)) == 4 for k in keys), raw)
                rows[raw] = dict(raw=raw, origin=origin, line=i, search_complete=v["search_complete"],
                                 candidate_keys=keys)
    p418 = read(HERE.parent / "p418_tamlayan_tamlanan/onbellek.json")
    for row in p418:
        if row["raw"] in wanted:
            require(rows[row["raw"]] == row, row["raw"])
    write("onbellek.json", rows)
    controls = read(HERE.parent / "p417_baglam_isaretleri_archive/summary.json")["controls"]
    require(len(controls["spelling"]) == 3 and len(controls["no_native_path"]) == 52, "Kontroller")
    return dict(previous_edges=len(links), previous_probes=len(probes), train_extension=1,
                synthetic=len(cases)-1, new_cached=len(rows), native_needed=sorted(wanted-rows.keys()),
                controls={k: len(v) for k, v in controls.items()})


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE / n for n in ("__init__.py", "hazirla.py", "sinir.py", "karsilastir.py",
                "rapor.py", "kontrol.py", "run.py", "BASLAT.cmd", "README.md",
                "INCELEME.md", "kesitler.json", "onbellek.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P423.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P423", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P423", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
