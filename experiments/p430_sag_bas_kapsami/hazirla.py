"""P430 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p429_sag_bas"
RUN = PREV / "runs/20261218T004525369129Z"
PIN = "f4d7964f1f6eb3187dca3dd0f654630f3365a91fe4ee988272e0eac4d56b2cda"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P424 Ana TRAIN · 3532 bağlantı ve 29 P429 kontrolü"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P429")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


CONTROLS = HERE.parent / "p417_baglam_isaretleri_archive/summary.json"


REF = HERE.parent / "p424_train_kapsam"
TABLE = REF / "runs/20261217T231946693232Z/tarama.jsonl"
TRAIN = ROOT / "results_architecture_p15/repaired-train.jsonl.gz"


def selected():
    with TABLE.open(encoding="utf8") as f:
        for line in f:
            s = json.loads(line)
            for e in s["edges"]:
                if e["ek"] in ("hypothesis","supported"):
                    yield s,e


def pair(s,e):
    return (f"{s['sid']}/{e['i']}", f"{s['sid']}/{e['j']}")


def materials(sources):
    from collections import Counter
    require(all(rel(p) in sources for p in (TABLE,TRAIN,REF/"preparation.json",CONTROLS,
            RUN/"karsilastirma.json",PREV/"bas.py")), "Girdiler")
    data = list(selected())
    check = [r["addresses"] for r in read(RUN/"karsilastirma.json")["targets"]]
    targets = [pair(s,e) for s,e in data]
    counts = Counter(e["ek"] for s,e in data)
    require(len(targets)==len(set(targets))==3532 and counts=={"hypothesis":3526,"supported":6}
            and len(check)==29 and set(targets).isdisjoint(map(tuple,check)), "P424, P429")
    write("adresler.json",dict(targets=targets,regression=check))
    inventory = dict(n=len(data), unique=len({(s["signature"],*e["slot"]) for s,e in data}),
                     contents=len({s["signature"] for s,e in data}),documents=len({s["document"] for s,e in data}))
    require(inventory==dict(n=3532,unique=3491,contents=3311,documents=260), "P424 toplamları")
    return dict(targets=inventory,states=counts,regression=29)
    

def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "adresler.json","kosu_denetimi.py")]
    files.append(ROOT / "DEVAM-NOKTASI-P430.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P430", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P430", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
