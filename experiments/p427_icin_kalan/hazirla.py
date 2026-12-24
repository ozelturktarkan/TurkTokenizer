"""P427 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p426_icin_baglari"
RUN = PREV / "runs/20261217T235255293585Z"
PIN = "5c3e1532f5e5cbf87e45caf135ac89b128d41545f7f2884576c9c98fb383db84"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P426 Ana TRAIN · COMMON sonrası 30 bağ ve ayrı kontroller"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P426")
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


P425 = HERE.parent / "p425_baglac_kapsami/runs/20261217T234057424292Z/baglar.jsonl"
WINDOW = 5


def materials(sources):
    note = read(PREV / "kosu_incelemesi.json")
    archive = read(RUN / "karsilastirma.json")
    targets = {tuple(r["addresses"]): r for r in note["queue"]}
    guards = {tuple(r["addresses"]) for r in archive["retained"]}
    sample = [r for r in archive["targets"] if r["states"]["COMMON"] == "hypothesis"]
    require(len(archive["targets"]) == 143 and len(guards) == 2 and
            len(targets) == len(sample) == len(note["queue"]) == 30 and
            set(targets) == {tuple(r["addresses"]) for r in sample} and
            len({r["signature"] for r in sample}) == 29 and len({r["document"] for r in sample}) == 9,
            "P426 adresleri")
    require(rel(P425) in sources and rel(CONTROLS) in sources, "P417 ve P425")
    links = {tuple(r["addresses"]): r for r in lines(P425) if tuple(r["addresses"]) in targets.keys() | guards}
    require(set(links) == targets.keys() | guards, "P425 adresleri")
    source = [p for p,q in targets.items() if q["group"] == "source_review"]
    require(source == [("3.149.36/1","3.149.36/3")] and targets[source[0]]["left"] == "Bunu",
            "Kaynak kontrolü")
    write("adresler.json", dict(targets=sorted(targets), controls=sorted(guards), source=source))
    needed = set()
    for r in sample + archive["retained"]:
        i, j, words = r["i"], r["j"], r["words"]
        p = tuple(r["addresses"])
        require(all(links[p][k] == r[k] for k in ("sid","words","i","j","signature","document","slot"))
                and links[p]["old"]["ek"] == "blocked", p)
        if p in targets:
            q = targets[p]
            require(i > 0 and words[i] == "için" and words[i-1] == q["left"] and
                    all(q[k] == r[k] for k in ("document","signature","phrase")), p)
        needed.update(words[max(0,i-3):j+WINDOW+1])
    for case in archive["constructed"]:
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
    for p,r in links.items():
        left, right = (cache[r["words"][r[k]]] for k in ("i","j"))
        require(left["search_complete"] and right["search_complete"] and r["pairs"] and
                all(a in left["candidate_keys"] and b in right["candidate_keys"] for a,b in r["pairs"]), p)
    baseline = read(PREV/"onbellek.json")
    require(all(cache[w] == baseline[w] for w in needed.intersection(baseline)), "P426 önbelleği")
    write("onbellek.json", cache)
    return dict(targets=30, contents=29, documents=9, groups=note["queue_counts"],
                source=1, eligible=29, previous_defer=113, guards=2,
                constructed=len(archive["constructed"]), cached=len(cache),
                absent=sorted(needed-cache.keys()), incomplete=sorted(
                    w for w,c in cache.items() if not c["search_complete"] or not c["candidate_keys"]))


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","baglam.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","onbellek.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P427.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P427", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P427", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
