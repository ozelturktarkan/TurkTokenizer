"""P426 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p425_baglac_kapsami"
RUN = PREV / "runs/20261217T234057424292Z"
PIN = "4b1dca2c3d8b971f846a709f0119bf4bd75e01cd492d61bb50e2cf3cf1366f34"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P425 Ana TRAIN · 143 için bağlantısı ve ayrı kontroller"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P425")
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


CONTROLS = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


def materials(sources):
    note = read(PREV / "kosu_incelemesi.json")
    targets = {tuple(a) for a in note["icin"]["addresses"]}
    guards = {tuple(r["addresses"]) for r in note["candidates"]} - targets
    archive = {tuple(r["addresses"]): r for r in lines(RUN/"baglar.jsonl")}
    require(len(archive) == 1845 and len(guards) == 2 and len(targets) == 143, "P425 adresleri")
    require(targets == {p for p, r in archive.items() if r["words"][r["i"]] == "için"}, "Sol uçlar")
    sample = [archive[p] for p in targets]
    require(sum(r["trial"]["ek"] == "hypothesis" for r in sample) == 128 and
            sum(r["trial"]["ek"] == "defer" for r in sample) == 15 and
            len({r["signature"] for r in sample}) == 141 and len({r["document"] for r in sample}) == 36,
            "P425 başlangıcı")
    write("adresler.json", dict(targets=sorted(targets), controls=sorted(guards)))
    needed = set()
    for p in targets | guards:
        r = archive[p]
        i, j = r["i"], r["j"]
        needed.update(r["words"][max(0,i-1):i+1])
        needed.add(r["words"][j])
    for case in read(HERE / "ornekler.json"):
        needed.update(case["words"])
    headers = tuple(('{"raw":'+json.dumps(w, ensure_ascii=False)+',').encode() for w in needed)
    cache = {}
    for origin, path in (("P11","results_architecture_p11/native-trained/typed-train-candidates.jsonl.gz"),
                         ("P21","results_architecture_p21/candidate-delta.jsonl.gz")):
        require(path in sources, path)
        with gzip.open(ROOT / path, "rb") as f:
            for n, line in enumerate(f, 1):
                if line.startswith(b'{"raw":"') and not line.startswith(headers) and b'\\' not in line[:32]:
                    continue
                entry = json.loads(line)
                w = entry["raw"]
                if w in needed:
                    keys = sorted({x["key"] for x in entry["paths"]})
                    require(all(len(json.loads(k)) == 4 for k in keys), w)
                    cache[w] = dict(raw=w, origin=origin, line=n, search_complete=entry["search_complete"],
                                    candidate_keys=keys)
    for p in targets | guards:
        r = archive[p]
        left, right = (cache[r["words"][r[k]]] for k in ("i","j"))
        require(left["search_complete"] and right["search_complete"] and r["pairs"] and
                all(a in left["candidate_keys"] and b in right["candidate_keys"] for a,b in r["pairs"]), p)
    require(rel(CONTROLS) in sources, "P417")
    write("onbellek.json", cache)
    return dict(targets=143, contents=141, documents=36, previous_open=128, previous_defer=15,
                guards=2, constructed=len(read(HERE/"ornekler.json")), cached=len(cache),
                absent=sorted(needed-cache.keys()))


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","ilgec.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md","ornekler.json",
              "adresler.json","onbellek.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P426.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P426", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P426", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
