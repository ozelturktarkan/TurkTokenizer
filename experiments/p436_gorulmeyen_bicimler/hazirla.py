"""P436 hazırlığı. Geçmiş kayıtları doğrular, aday üretmez, kuralları çalıştırmaz."""
from pathlib import Path
import ast
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "p435_train_aday_denetimi"
RUN = PREV / "runs/20261218T022834536004Z"
PIN = "43793b96111d336505a6800bef71888b703f3d442cc82b32ab10c74264be4414"
A1 = "5b91c209c17834816a2c8a07ab70e3a0880ed6e6c1f612c9e2534e4fde2e10b6"
SPLIT = "P21 TRAIN · iç öğrenme ve iç geliştirme · önceden kaydedilmiş öneriler"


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
            and receipt["a1_contract_id"] == prep["a1_contract_id"] == A1, "P435")
    for base, table in [(ROOT, prep["sources"]), (ROOT, prep["package"]),
                        (PREV, audit["outputs"]), (RUN, receipt["outputs"])]:
        for name, expected in table.items():
            pin(base / name, expected)
    lock = read(ROOT / "releases/p21-stable/lock.json")
    require(lock["a1_contract_id"] == A1 and lock["vocabulary_size"] == 345127, "P21")
    pin(ROOT / "typed_candidates_p21.py", lock["files_sha256"]["typed_candidates_p21.py"])
    return sources


ARCH = ROOT/"results_architecture_p21"
OLD = ROOT/"results_architecture_p17"
AUTH = OLD/"curriculum-train-metadata.json"
NAT = ARCH/"native-trained/example-metadata.jsonl.gz"
DOCS = ARCH/"document-plan.json"
REF = ARCH/"inner-frequencies.json"
LEDGER = RUN/"konumlar.jsonl.gz"
def lines(path):
    with (gzip.open(path,"rt",encoding="utf8") if path.suffix==".gz" else path.open(encoding="utf8")) as f:
        for line in f:
            yield json.loads(line)


def materials(sources):
    def pin(path,sha):
        require(digest(path)==sha and sources.get(rel(path),sha)==sha,rel(path))
        sources[rel(path)]=sha
    old = OLD/"release-receipt.json"
    pin(old,"884137fa701bc2daba7cd7f06835362c166081a6010e86b7a376f3a625860292")
    r = read(ARCH/"release-receipt.json")
    require(rel(ARCH/"release-receipt.json") in sources and not read(old)["sealed_used"] and
            digest(old) in json.dumps(r["parents"]),"P17")
    pin(AUTH,read(old)["artifact_sha256"][AUTH.name])
    pin(ARCH/"inner-fit.json",r["artifact_sha256"]["inner-fit.json"])
    code = ROOT/"training_controls/architecture_p21/native_train.py"
    pin(code,r["source_sha256"][str(code.relative_to(ROOT))])
    lock = read(ROOT/"releases/p21-stable/lock.json")["files_sha256"]
    for k in ["upstream/base/src/r5/lexicon.py","upstream/base/data/lexicon-combined.dict",
              "data/s04/lexicon-additions.dict","data/s06e-r5/lexical-readings.json",
              "context_p19.py","path_ranker_p21.py","typed_candidates_p21.py","surface_candidates_p21.py"]:
        pin(ROOT/k,lock[k])
    require(all(rel(p) in sources for p in (NAT,DOCS,REF,LEDGER,RUN/"result.json",RUN/"baglar.jsonl",
            RUN/"kontroller.json")),"P435")
    p = read(RUN/"result.json")
    require(p["phase"]=="P435" and not p["training_applied"],"Kapsam")
    return dict(tokens=p["totals"]["tokens"],sentences=p["totals"]["sentences"],
                supervised=read(ARCH/"inner-fit.json")["natural_examples"],authored=len(read(AUTH)),
                proposals=p["totals"]["proposals"],excluded=sum(p["stats"]["group_-1"].values()),
                source_targets=p["frequencies"]["inner"])


def build():
    sources = previous()
    inventory = materials(sources)
    files = [HERE/n for n in ("__init__.py","hazirla.py","kanit.py","incele.py","kontrol.py",
              "rapor.py","run.py","BASLAT.cmd","README.md","YONTEM.md",
              "kosu_denetimi.py")]
    files.append(ROOT / "DEVAM-NOKTASI-P436.md")
    for path in files:
        if path.suffix == ".py":
            compile(ast.parse(path.read_text(encoding="utf-8-sig")), rel(path), "exec")
    write("preparation.json", dict(phase="P436", a1_contract_id=A1, split=SPLIT, source_run=RUN.name,
          sources=sources, package={rel(p): digest(p) for p in files}, inventory=inventory,
          agent_draft=True, model_training=False, production_changed=False, sealed_test_used=False))
    print("P436", inventory, len(sources), "kaynak", len(files), "dosya")


if __name__ == "__main__":
    build()
