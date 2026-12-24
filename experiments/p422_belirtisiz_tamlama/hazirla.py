"""P422 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p421_yanlis_askiya_alma"
RUN = PREV / "runs/20261217T205731343689Z"
PIN = "fb8d2160357a1ac7ac73bc2c42faabf8fb548984804651bed25f898ad2b069a2"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P420, P421, iki TRAIN kesiti ve üç kurma karşı örnek"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P421")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    p415 = HERE.parent / "p415_tanimlama_ikinci_inceleme_archive/receipt.json"
    pin(p415, "f7c3196866aaa07a38279f5d798e8f6dc937a8e05c48ae01964ebacebddb46c2")
    pin(ROOT / TRAIN, read(p415)["source_sha256"][TRAIN])
    return sources


TRAIN = "results_architecture_p15/repaired-train.jsonl.gz"
P418 = HERE.parent / "p418_tamlayan_tamlanan"
P420 = HERE.parent / "p420_tamlayan_turu_kisi"
OLD = P420 / "runs/20261217T192836605452Z"


def materials(sources):
    # Yalnız önceden belirtilmiş TRAIN parçaları. Etiket veya kabul bilgisi taşınmaz.
    wanted_spans = {"1.15.172": "evin kapısı çalındı",
                    "2.1.3367": "Dizin hizmeti erişimini veya nesne erişimini denetlemek"}
    spans = {}
    with gzip.open(ROOT / TRAIN, "rt", encoding="utf8") as f:
        for line in f:
            if not any(sid in line for sid in wanted_spans):
                continue
            v = json.loads(line)
            sid = v["id"]
            if sid not in wanted_spans:
                continue
            full = [w["raw"] for w in v["tokens"]]
            words = wanted_spans[sid].split()
            start, = [i for i in range(len(full)) if full[i:i+len(words)] == words]
            require(sid not in spans, sid)
            spans[sid] = dict(start=start, words=full[start:start+len(words)])
    require(spans.keys() == wanted_spans.keys(), "TRAIN kesitleri")
    write("kesitler.json", spans)
    wanted = {w for span in spans.values() for w in span["words"]}
    wanted.update("bahçe duvarına bakıyor girişini otopark engelliyor".split())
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
    require(rows.keys() == wanted, "Önbellek eksik")
    controls = read(HERE.parent / "p417_baglam_isaretleri_archive/summary.json")["controls"]
    require(len(controls["spelling"]) == 3 and len(controls["no_native_path"]) == 52, "P417")
    inventory = {}
    for n, d in (("P420", OLD), ("P421", RUN)):
        path = d / "baglar.jsonl"
        require(rel(path) in sources, n)
        records = list(map(json.loads, path.read_text(encoding="utf8").splitlines()))
        inventory[n] = dict(records=len(records), edges=sum(len(r["edges"]) for r in records))
    require([v["edges"] for v in inventory.values()] == [196, 5], "Geçmiş bağ sayısı")
    return dict(graphs=inventory, train_excerpts=len(spans), cache=len(rows),
                synthetic=3, separate_controls={k: len(v) for k, v in controls.items()})


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE / n for n in ("__init__.py", "hazirla.py", "baglam.py", "karsilastir.py",
                "rapor.py", "kontrol.py", "run.py", "BASLAT.cmd", "README.md",
                "INCELEME.md", "kesitler.json", "onbellek.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P422.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P422", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P422", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
