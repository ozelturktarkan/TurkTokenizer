"""P421 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p420_tamlayan_turu_kisi"
RUN = PREV / "runs/20261217T192836605452Z"
PIN = "5be1e746a051bd081749ed1be24a47f8eba0c9380cb80b4cc3aa7364b69a92be"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "Dört tasarlanmış geliştirme örneği"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P420")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


def materials(sources):
    texts = read(HERE / "metinler.json")
    refs = read(HERE / "beklentiler.json")
    tokens = {k: re.findall(r"\w+", v) for k, v in texts.items()}
    require(list(texts) == list("ABCD") and len(refs) == 5 and
            [r["case"] for r in refs if r["positive"]] == list("ABCD"), "Dört örnek")
    for r in refs:
        words = tokens[r["case"]]
        require(r["phrase"] == words[r["owner"]] + " → " + words[r["head"]], r["case"])
    wanted = {w for group in tokens.values() for w in group}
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
    return dict(cases=len(texts), positive=4, negative=1, surfaces=len(wanted),
                cached=len(rows), native_needed=sorted(wanted - rows.keys()))


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE / n for n in ("__init__.py", "hazirla.py", "zincir.py", "karsilastir.py",
                "rapor.py", "kontrol.py", "run.py",
                "BASLAT.cmd", "README.md", "metinler.json", "beklentiler.json", "onbellek.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P421.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P421", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P421", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
