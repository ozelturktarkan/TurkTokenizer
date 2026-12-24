"""P433 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p432_adil_fiilimsi"
RUN = PREV / "runs/20261218T012413208998Z"
PIN = "3057ce0e65e22bedab0431159b6a475639e7d2a9d8d29d69828f3ad81217a13a"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P430 TRAIN · 18 niteleyici, sekiz karşı kanıt ve 29 ayrı kontrol"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P432")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


CONTROLS = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


P429 = HERE.parent / "p429_sag_bas/runs/20261218T004525369129Z/karsilastirma.json"
REF = HERE.parent / "p424_train_kapsam/preparation.json"


def lines(path):
    with path.open(encoding="utf8") as f:
        for line in f:
            yield json.loads(line)


P430 = HERE.parent / "p430_sag_bas_kapsami/runs/20261218T005134294304Z/baglar.jsonl"


P431 = HERE.parent / "p431_iyelik_karsi_kanit/runs/20261218T010334191969Z"


def materials(sources):
    require(all(rel(p) in sources for p in (P430,REF,P429,CONTROLS,P431/"baglar.jsonl",
            P431/"kontroller.json",RUN/"baglar.jsonl",RUN/"kontroller.json")), "Girdiler")
    rows = list(lines(P431/"baglar.jsonl"))
    primary = [r["addresses"] for r in rows if r["proof"]["review"]=="rival" and r["old_role"]=="modifier"]
    guard = [r["addresses"] for r in rows if r["flagged"] and r["proof"]["signal"]["joint"]]
    controls = [r["addresses"] for r in read(P431/"kontroller.json")["comparison"]]
    require(len(rows)==len({tuple(r["addresses"]) for r in rows})==3532 and len(primary)==18 and
            len(guard)==8 and len(controls)==29 and
            set(map(tuple,controls)).isdisjoint(tuple(r["addresses"]) for r in rows), "Kapsam")
    require(primary==[r["addresses"] for r in read(PREV/"kosu_incelemesi.json")["queue"]],"P432 kuyruğu")
    write("adresler.json",dict(primary=primary,guard=guard,regression=controls))
    return dict(total=3532,primary=18,guard=8,regression=29,excluded=55)


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","kanit.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","kosu_denetimi.py")]
    files.append(ROOT / "DEVAM-NOKTASI-P433.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P433", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P433", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
