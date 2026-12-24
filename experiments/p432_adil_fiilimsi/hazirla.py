"""P432 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p431_iyelik_karsi_kanit"
RUN = PREV / "runs/20261218T010334191969Z"
PIN = "6a326a6ce51c446a5da967fc615624e571345e9e6c3fc1b1c1b662d7899b3cab"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P431 TRAIN · 3532 bağlantıda adıl sonrası fiilimsi ve 29 ayrı kontrol"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P431")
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


def materials(sources):
    require(all(rel(p) in sources for p in (P430,REF,P429,CONTROLS,RUN/"baglar.jsonl",RUN/"kontroller.json")),
            "Girdi")
    rows = list(lines(RUN/"baglar.jsonl"))
    examples = [r["addresses"] for r in rows if r["old_role"]=="pronoun"]
    base = [r["addresses"] for r in lines(P430) if r["evidence"]["pronouns"]]
    controls = read(RUN/"kontroller.json")["comparison"]
    addresses = [r["addresses"] for r in controls]
    require(len(rows)==len({tuple(r["addresses"]) for r in rows})==3532 and len(examples)==8
            and len(base)==19 and set(map(tuple,examples))<=set(map(tuple,base)), "P430/P431")
    require(len(controls)==29 and sum(r["old_role"]=="pronoun" for r in controls)==3 and
            set(map(tuple,addresses)).isdisjoint(tuple(r["addresses"]) for r in rows), "P429")
    write("adresler.json",dict(primary=examples,pronoun_candidates=base,regression=addresses))
    return dict(total=3532,primary=8,pronoun_candidates=19,regression=29,prior_pronouns=3,excluded=55)


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","kanit.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","kosu_denetimi.py")]
    files.append(ROOT / "DEVAM-NOKTASI-P432.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P432", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P432", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
