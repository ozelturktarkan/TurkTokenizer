"""P429 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p428_yuklem_kaniti"
RUN = PREV / "runs/20261218T003224277151Z"
PIN = "0d4b3f031502e4af2e24cd80eced0dcb7871fffefda588080bf5dfec974e3003"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P428 Ana TRAIN · 29 bağda sağ baş okuması ve ayrı kontroller"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P428")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


CONTROLS = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


BASE = HERE.parent / "p427_icin_kalan"
PRIOR = BASE / "runs/20261218T001142206125Z/karsilastirma.json"
CACHE = BASE / "onbellek.json"


def materials(sources):
    require(all(rel(p) in sources for p in (PRIOR,CACHE,CONTROLS,RUN/"karsilastirma.json")), "Girdi")
    archive = read(RUN/"karsilastirma.json")
    rows = archive["targets"]
    old = {tuple(r["addresses"]):r for r in read(PRIOR)["targets"] if not r["source_review"]}
    cache = read(CACHE)
    targets = [r["addresses"] for r in rows]
    require(len(rows) == len(old) == 29 and set(map(tuple,targets)) == set(old)
            and len({r["signature"] for r in rows}) == 28 and len({r["document"] for r in rows}) == 8,
            "P428 adresleri")
    require(archive["reserved"] == read(CONTROLS)["controls"] and len(archive["carried"]) == 113 and
            len(archive["constructed"]) == 5 and len(archive["retained"]) == 2 and len(archive["anchors"]) == 4
            and [r["addresses"] for r in archive["source"]] == [["3.149.36/1","3.149.36/3"]], "Kontroller")
    reserved = set(archive["reserved"]["spelling"]+archive["reserved"]["no_native_path"])
    require(len(reserved) == 55, "P417")
    sites = paths = 0
    for r in rows:
        p, j = tuple(r["addresses"]), r["j"]
        a = old[p]
        require(all(a[k] == r[k] for k in ("signature","slot","sid","document","words","i","j")), p)
        info = a["info"]
        ix = info["indices"]
        require(j in ix and ix == list(range(min(ix),max(ix)+1)) and max(ix) <= j+5, p)
        for n in ix:
            c = cache[r["words"][n]]
            require(c["search_complete"] and c["candidate_keys"] and f"{r['sid']}/{n}" not in reserved,p)
        linked = set(info["linked"])
        require(linked and linked <= set(cache[r["words"][j]]["candidate_keys"]) and
                linked <= {b for g,b in a["pairs"] if g in info["roles"]["genitive"]}, p)
        for s in r["sites"]:
            require(s["index"] in ix and j < s["index"] <= j+5 and
                    s["evidence"]["BAGLAM"] == bool(s["kept"]["BAGLAM"]), p)
            sites += s["evidence"]["BAGLAM"]
            paths += len(s["kept"]["BAGLAM"])
    require((sites,paths) == (21,35) and sum(r["states"]["BAGLAM"]=="defer" for r in rows)==20, "Taban")
    probes = read(HERE/"ornekler.json")
    require(set(probes) <= {a for a,b in targets}, "Kesitler")
    write("adresler.json", dict(targets=targets,source=archive["source"][0]["addresses"],
          controls=[q["addresses"] for q in archive["retained"]]))
    return dict(targets=29, contents=28, documents=8, previous_defer=20, previous_open=9, sites=sites,
                paths=paths, carried=113, source=1, reserved=55, probes=len(probes))


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","bas.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","ornekler.json","kosu_denetimi.py")]
    files.append(ROOT / "DEVAM-NOKTASI-P429.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P429", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P429", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
