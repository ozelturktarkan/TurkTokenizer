"""P428 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p427_icin_kalan"
RUN = PREV / "runs/20261218T001142206125Z"
PIN = "a09669e09c04e30ef8d2d946c9faf313b8ee7d5a677075e36b9fb8a9d8e54843"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P427 Ana TRAIN · 29 bağda yüklem kanıtı ve ayrı kontroller"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P427")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


CONTROLS = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


CACHE = PREV / "onbellek.json"
WINDOW = 5


def materials(sources):
    require(all(rel(p) in sources for p in (CONTROLS,CACHE,RUN/"karsilastirma.json")), "Önceki girdiler")
    archive = read(RUN/"karsilastirma.json")
    note = read(PREV/"kosu_incelemesi.json")
    cache = read(CACHE)
    old = read(RUN/"result.json")
    rows = [r for r in archive["targets"] if not r["source_review"]]
    source = [r["addresses"] for r in archive["targets"] if r["source_review"]]
    targets = [r["addresses"] for r in rows]
    guards = [r["addresses"] for r in archive["retained"]]
    require(source == note["source"] == [["3.149.36/1","3.149.36/3"]] and
            {tuple(r["addresses"]) for r in note["observations"]} == set(map(tuple,targets+source)) and
            len(targets) == len(set(map(tuple,targets))) == 29 and len(guards) == 2 and
            len(archive["constructed"]) == 5 and len(archive["carried"]) == 113 and
            len(archive["anchors"]) == 4, "P427 kapsamı")
    require(old["cases"] == archive["targets"] and old["eligible"] ==
            dict(n=29,unique=28,contents=28,documents=8) and
            sum(r["states"]["BIRLIKTE"] == "defer" for r in rows) == 22, "P427 başlangıcı")
    reserve = read(CONTROLS)["controls"]
    blocked = set(reserve["spelling"] + reserve["no_native_path"])
    require(len(blocked) == 55 and len(reserve["spelling"]) == 3, "P417")
    sites = []
    for r in rows:
        info, words, j = r["info"], r["words"], r["j"]
        positions = info["indices"]
        require(j in positions and positions == list(range(min(positions),max(positions)+1)) and
                max(positions) <= j+WINDOW and all(f"{r['sid']}/{n}" not in blocked for n in positions),
                r["addresses"])
        for n in positions:
            c = cache[words[n]]
            require(c["search_complete"] and c["candidate_keys"] and c["raw"] == words[n], words[n])
        for p in info["predicates"]:
            n = p["index"]
            keys = cache[words[n]]["candidate_keys"]
            require(j < n <= j+WINDOW and n in positions and n-1 in positions and
                    len(keys) == p["total"] and p["keys"] and set(p["keys"]) <= set(keys) and
                    len(p["keys"]) == len(set(p["keys"])), r["addresses"])
            sites.append(dict(addresses=r["addresses"], index=n, paths=len(p["keys"])))
    require(len(sites) == len({(*s["addresses"],s["index"]) for s in sites}) == 26
            and sum(s["paths"] for s in sites) == 41, "P427 yüklem izleri")
    probes = read(HERE/"ornekler.json")
    lookup = {r["addresses"][0]:r for r in rows}
    for a, expected in probes.items():
        r = lookup[a]
        require([r["words"][p["index"]] for p in r["info"]["predicates"]] == list(expected), a)
    write("adresler.json", dict(targets=targets, source=source, controls=guards, sites=sites))
    return dict(targets=29, contents=28, documents=8, sites=26, paths=41, window=WINDOW,
                previous_hold=22, previous_open=7, carried=113, source=1, natural=len(guards),
                constructed=5, diagnostics=len(probes), reserved=len(blocked))


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","yuklem.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","ornekler.json")]
    files.append(ROOT / "DEVAM-NOKTASI-P428.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P428", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P428", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
